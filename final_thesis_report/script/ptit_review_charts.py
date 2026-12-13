"""Create English-language charts for the thesis from archived run outputs."""

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / 'final_thesis_report/figure/review_charts_vi'
RUNS = 'data/runs/'
CARIES = 'docs/reports/post09/caries/'
TEAL, BLUE, ORANGE, RED = '#08786f', '#315c93', '#a85615', '#ad4751'
AP50, AP_STRICT = 'metrics/mAP50(B)', 'metrics/mAP50-95(B)'
PRECISION, RECALL = 'metrics/precision(B)', 'metrics/recall(B)'
SOURCES = {}

DETECTORS = (
    ('Dental caries (YOLO26n)', RUNS + 'E1_full_v4/experiments/E1_caries_seed42/results.csv'),
    ('Gingival regions (YOLOv8n)', RUNS + 'gum_binary_v8n_v4/runs/gum_binary_v8n/results.csv'),
    ('Dental calculus (YOLO26s Extra COCO)', RUNS +
     'calculus_extra-coco-26_v1/runs/calculus_dual_yolo26s/results.csv'),
    ('Dental crowding (YOLO26s + FIPDZ)', RUNS + 'crowding_fipdz_addon_yolo26s_20261121/results.csv'),
    ('Dental spacing (YOLO26s + CIoU–NWD)', 'spacing_nwd/ciou_nwd_results.csv'),
)


def source(path):
    file = ROOT / path
    SOURCES[path] = hashlib.sha256(file.read_bytes()).hexdigest()
    return file


def csv(path):
    frame = pd.read_csv(source(path))
    frame.columns = frame.columns.str.strip()
    return frame


def data(path):
    return json.loads(source(path).read_text(encoding='utf-8'))


def save(fig, name):
    fig.savefig(OUTPUT / (name + '.png'), dpi=240, facecolor='white')
    plt.close(fig)


def percentage(ax, upper=100):
    ax.set_ylim(0, upper)
    ax.set_ylabel('%')


def epoch_plot(ax, frame, columns, labels, colors, *, as_percent=False):
    if not frame.epoch.is_monotonic_increasing or frame.epoch.duplicated().any():
        raise ValueError('Expected a unique chronological sequence of epochs.')
    for column, label, color in zip(columns, labels, colors, strict=True):
        values = frame[column].to_numpy()
        if not np.isfinite(values).all():
            raise ValueError(f'Nonfinite history values in {column}.')
        ax.plot(frame.epoch, values * (100 if as_percent else 1), color=color, label=label)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=6))
    ax.set_xlabel('Epoch')


def detector_history(runs, name):
    fig, axes = plt.subplots(len(runs), 2, figsize=(8.2, 2.35 * len(runs) + .65),
                             layout='constrained', squeeze=False)
    for (title, path), (loss, metric) in zip(runs, axes, strict=True):
        history = csv(path)
        metric_title = 'Close-up validation' if 'Extra COCO' in title else 'Validation metrics'
        for ax, subtitle in ((loss, 'Bounding-box regression loss'), (metric, metric_title)):
            ax.set_title(f'{title}\n{subtitle}', fontsize=11, loc='left')
        epoch_plot(loss, history, ('train/box_loss', 'val/box_loss'), ('Training', 'Validation'), (TEAL, ORANGE))
        loss.set_ylabel('Box loss')
        epoch_plot(metric, history, (AP50, AP_STRICT), ('mAP50', 'mAP50–95'), (BLUE, ORANGE), as_percent=True)
        percentage(metric)
    axes[0, 0].legend(loc='best')
    axes[0, 1].legend(loc='lower right')
    save(fig, name)


def roi_history():
    path = RUNS + 'ROI_09_2_v1/dentalselfie-09-2-imbalance-ablation/full/R2_raw_CBCE/'
    frame = csv(path + 'history.csv')
    fig, (loss, score) = plt.subplots(1, 2, figsize=(8.2, 3.05), layout='constrained')
    epoch_plot(loss, frame, ('train_loss', 'val_loss'), ('Training', 'Validation'), (TEAL, ORANGE))
    loss.set_title('Class-weighted cross-entropy', loc='left')
    loss.set_ylabel('Loss')
    loss.legend()
    epoch_plot(score, frame, ('accuracy', 'macro_f1'), ('Accuracy', 'Macro-F1'),
               (BLUE, ORANGE), as_percent=True)
    best = frame.loc[frame.macro_f1.idxmax()]
    final = data(path + 'metrics.json')['macro_f1']
    if not np.isclose(final, best.macro_f1, atol=1e-6, rtol=0):
        raise ValueError('ROI metric and history disagree.')
    score.axvline(best.epoch, color='#717171', ls=':', lw=1.3)
    score.scatter(best.epoch, best.macro_f1 * 100, color=ORANGE, zorder=3)
    score.text(.03, .24, f'Peak macro-F1 at epoch {int(best.epoch)}', transform=score.transAxes)
    score.set_title('Validation (1,920 gingival ROIs)', loc='left')
    percentage(score)
    score.legend(loc='lower left')
    save(fig, '03_roi_history')


def caries_threshold():
    events = csv(CARIES + 'prediction_events.csv').query("variant == 'clean'")
    images = csv(CARIES + 'per_image_errors.csv').query("variant == 'clean'")
    protocol = data(CARIES + 'summary.json')
    base = protocol['protocol']['diagnostic_confidence']
    thresholds = np.linspace(base, .95, 141)
    fig, (pr, scores) = plt.subplots(1, 2, figsize=(8.2, 3.3), layout='constrained')
    for model, color in (('YOLOv8n', TEAL), ('YOLO26n', BLUE)):
        subset = events.loc[events.model == model]
        totals = images.loc[images.model == model].sum(numeric_only=True)
        tp = subset.kind.eq('true_positive').to_numpy()
        values = subset.score.to_numpy()
        mask = values[None, :] >= thresholds[:, None]
        matched = (mask & tp).sum(axis=1)
        all_predictions = mask.sum(axis=1)
        expected = sum(totals[key] for key in ('true_positive', 'unmatched', 'duplicate', 'localization'))
        if matched[0] != totals.true_positive or all_predictions[0] != expected:
            raise ValueError('Threshold curve does not reconstruct the audit operating point.')
        precision = np.divide(matched, all_predictions, out=np.full(len(matched), np.nan),
                              where=all_predictions > 0)
        recall = matched / protocol['validation_lesions']
        f1 = 2 * matched / (all_predictions + protocol['validation_lesions'])
        pr.plot(recall * 100, precision * 100, color=color, label=model)
        pr.scatter(recall[0] * 100, precision[0] * 100, color=color, s=32, zorder=3)
        scores.plot(thresholds, recall * 100, color=color, label=f'{model} recall')
        scores.plot(thresholds, f1 * 100, color=color, ls='--', label=f'{model} F1')
    pr.set(xlabel='Recall (%)', ylabel='Precision (%)', xlim=(0, 100), ylim=(0, 105))
    pr.set_title('Precision–recall at IoU ≥ 0.50', loc='left')
    pr.legend(loc='lower left', title='●  Threshold = 0.25')
    scores.set(xlabel='Detection score threshold', xlim=(base, .95))
    scores.set_title('Recall and F1 by threshold', loc='left')
    percentage(scores)
    scores.legend(loc='lower left', ncol=1)
    save(fig, '04_caries_threshold')


def horizontal_pairs(ax, labels, left, right, names, xlabel, colors=(TEAL, ORANGE)):
    y = np.arange(len(labels))
    for values, shift, name, color in zip((left, right), (-.19, .19), names, colors, strict=True):
        bars = ax.barh(y + shift, values, .33, label=name, color=color)
        ax.bar_label(bars, labels=[f'{n:g}' for n in values], padding=2, fontsize=9)
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    ax.set_xlim(0, max(max(left), max(right)) * 1.26)
    ax.legend(loc='upper right')


def caries_errors():
    images = csv(CARIES + 'per_image_errors.csv').query("variant == 'clean'")
    error_fields = ['missed', 'localization', 'unmatched', 'duplicate']
    counts = images.groupby('model')[error_fields].sum()
    size = csv(CARIES + 'size_recall.csv').query("variant == 'clean'")
    size = size.pivot(index='model', columns='size', values='recall') * 100
    names = ('YOLOv8n', 'YOLO26n')
    fig, (error, recall) = plt.subplots(2, 1, figsize=(8.2, 5.3), layout='constrained')
    horizontal_pairs(error, ('Missed annotations', 'Localization errors', 'Unmatched predictions', 'Duplicate predictions'),
                     *[counts.loc[name].tolist() for name in names], names, 'Count relative to source annotations')
    horizontal_pairs(recall, ('Medium boxes (n = 611)', 'Large boxes (n = 443)'),
                     *[size.loc[name, ['medium', 'large']].round(1).tolist() for name in names],
                     names, 'Recall (%)')
    recall.set_xlim(0, 112)
    recall.set_xticks([0, 20, 40, 60, 80, 100])
    recall.get_legend().remove()
    error.set_title('Detection errors on 327 unmodified images', loc='left')
    recall.set_title('Recall by annotated box size', loc='left')
    save(fig, '05_caries_errors')


def spacing_decisions():
    loss = data('spacing_nwd/comparison.json')['arms']
    crop = data(RUNS + 'spacing_context_crop_ablation_20261123/comparison.json')['arms']
    reference = loss['ciou_nwd']['primary_477']
    assert reference == crop['project_control']['primary_477']
    for key, (first, second) in enumerate(((loss['ciou_control']['primary_477'], reference),
                                          (reference, crop['context_crop']['primary_477'])), 1):
        delta = [(second[metric] - first[metric]) * 100 for metric in (PRECISION, RECALL, AP50, AP_STRICT)]
        if key == 1:
            fig, axes = plt.subplots(2, 1, figsize=(8.2, 4.8), layout='constrained')
        ax = axes[key - 1]
        ax.set_title(('1. CIoU–NWD vs. CIoU', '2. Adding context crops vs. the CIoU–NWD reference')[key - 1],
                     loc='left')
        bars = ax.barh(['Precision', 'Recall', 'AP50', 'AP50–95'], delta, height=.58,
                       color=[TEAL if change >= 0 else RED for change in delta])
        ax.axvline(0, color='#45535c', lw=1)
        ax.bar_label(bars, labels=[f'{n:+.2f}' for n in delta], padding=3)
        ax.set_xlim(-3.6, 8)
        ax.invert_yaxis()
    axes[-1].set_xlabel('Change on the same 477 validation images (percentage points)')
    save(fig, '06_spacing_decisions')


def quantization():
    path = 'docs/reports/android/INT8_QDQ_SCREEN_2026-11-25.md'
    lines = [fields for line in source(path).read_text(encoding='utf-8').splitlines()
             if line.startswith('| ') and len(fields := line.strip('|').split(' | ')) == 6
             and fields[1].endswith(' MB')]
    if len(lines) != 5:
        raise ValueError('Expected five model rows in the archived INT8 table.')
    size_fp, size_int, time_fp, time_int, count = [], [], [], [], []
    for row in lines:
        size_fp.append(float(row[1].split()[0]))
        size_int.append(float(row[2].split()[0]))
        count.append(int(row[4].split()[0]))
        left, right = row[5].strip().removesuffix(' ms').split(' -> ')
        time_fp.append(float(left))
        time_int.append(float(right))
    labels = ('Dental caries', 'Gingival regions', 'Dental calculus', 'Dental crowding', 'Dental spacing')
    fig, (size, time) = plt.subplots(2, 1, figsize=(8.2, 4.9), layout='constrained')
    names = ('FP32 (shipped)', 'INT8 (candidate)')
    horizontal_pairs(size, labels, size_fp, size_int, names, 'ONNX model size (MB)')
    horizontal_pairs(time, [f'{label} ({n}/5)' for label, n in zip(labels, count, strict=True)],
                     time_fp, time_int, names, 'Median inference latency on a workstation CPU (ms)')
    time.set_xlim(0, 155)
    size.set_title('Model size by numeric precision', loc='left')
    time.set_title('Latency and images with changed detection counts', loc='left')
    save(fig, '07_quantization')


def spacing_matched_history():
    control = csv('spacing_nwd/ciou_control_results.csv')
    candidate = csv('spacing_nwd/ciou_nwd_results.csv')
    last_common = int(min(control.epoch.max(), candidate.epoch.max()))
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 3.2), layout='constrained')
    for ax, metric, label in zip(axes, (AP50, RECALL), ('AP50', 'Recall'), strict=True):
        for frame, name, color in ((control, 'CIoU', TEAL), (candidate, 'CIoU–NWD', BLUE)):
            epoch_plot(ax, frame, (metric,), (name,), (color,), as_percent=True)
            point = frame.loc[frame.epoch == last_common, metric].item() * 100
            ax.scatter(last_common, point, color=color, s=27, zorder=3)
        ax.axvline(last_common, color='#717171', ls=':', lw=1.15)
        ax.set_title(f'{label} at the shared epoch ({last_common})', loc='left')
        percentage(ax)
        ax.legend(loc='lower right')
    save(fig, '08_spacing_matched_history')


def main():
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.labelsize': 10,
        'axes.grid': True, 'axes.axisbelow': True, 'grid.color': '#dbe4ea', 'grid.linewidth': .65,
        'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#8c9ba5',
        'legend.fontsize': 8.5, 'legend.framealpha': .96, 'lines.linewidth': 2,
        'text.color': '#18252f', 'axes.labelcolor': '#18252f',
    })
    OUTPUT.mkdir(parents=True, exist_ok=True)
    detector_history(DETECTORS[:3], '01_detector_health_history')
    detector_history(DETECTORS[3:], '02_detector_alignment_history')
    roi_history()
    caries_threshold()
    caries_errors()
    spacing_decisions()
    quantization()
    spacing_matched_history()
    (OUTPUT / 'source_sha256.json').write_text(json.dumps(SOURCES, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
