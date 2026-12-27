import { useEffect, useState } from 'react';
import { Flag, Minus, Plus, RotateCcw, SlidersHorizontal, Images } from 'lucide-react';
import type { LocalScan } from './main';

const labels: Record<string, string> = {
  caries: 'Caries', calculus: 'Calculus', gingiva: 'Gums', crowding: 'Crowding', spacing: 'Spacing'
};
const flagKey = (id: string) => 'dentalselfie.second-opinion.' + id;
export function clearFlag(id: string) {
  try { localStorage.removeItem(flagKey(id)); } catch { /* Storage may be unavailable. */ }
}
export function isFlagged(id: string) {
  try { return localStorage.getItem(flagKey(id)) === '1'; } catch { return false; }
}

export function SecondOpinion({ id }: { id: string }) {
  const [flagged, setFlag] = useState(() => isFlagged(id));
  const [failed, setFailed] = useState(false);
  function toggle() {
    try {
      if (flagged) localStorage.removeItem(flagKey(id));
      else localStorage.setItem(flagKey(id), '1');
      setFlag(!flagged);
      setFailed(false);
    } catch { setFailed(true); }
  }
  return <button className="opinion" type="button" onClick={toggle} aria-pressed={flagged}>
    <Flag size={18} fill={flagged ? 'currentColor' : 'none'}/>
    <span>{flagged ? 'Flagged for second opinion' : 'Flag for second opinion'}
      <small role="status">{failed ? 'Could not update this flag.' : 'Local reminder only. No message is sent.'}</small>
    </span>
  </button>;
}

type Run = { boxes: LocalScan['boxes']; baseline: number; cutoff: number; savedOnly: boolean };
let nextToken = Date.now();

export function useThresholdReview(scan: LocalScan, scans: LocalScan[]) {
  const models = scan.group === 'disease' ? ['caries','calculus','gingiva'] : ['crowding','spacing'];
  const [enabled, enable] = useState(false);
  const [model, choose] = useState(() => models.find(m => m === scan.boxes[0]?.model) ?? models[0]);
  const [cache, save] = useState<Record<string, Run>>({});
  const [error, fail] = useState(false);
  const run = cache[model];
  useEffect(() => {
    if (!enabled || run || error) return;
    function accept(boxes: LocalScan['boxes'], baseline: number, savedOnly: boolean) {
      const sorted = boxes.filter(b => b.model === model).sort((a,b) => b.score - a.score);
      save(previous => ({ ...previous, [model]: { boxes: sorted, baseline, cutoff: baseline, savedOnly } }));
    }
    const bridge = window.DentalSelfieNative;
    if (!bridge?.reviewScan) {
      accept(scan.boxes, 0, true);
      return;
    }
    const token = String(++nextToken);
    const timeout = window.setTimeout(() => fail(true), 45000);
    window.onScanReview = (key, result) => {
      if (key !== token) return;
      clearTimeout(timeout);
      if (result.error || !result.boxes || result.threshold === undefined) fail(true);
      else accept(result.boxes, result.threshold, false);
    };
    try { bridge.reviewScan(scan.id, model, token); } catch { fail(true); }
    return () => { clearTimeout(timeout); delete window.onScanReview; };
  }, [scan, enabled, model, run, error]);

  const others = scans.filter(s => s.id !== scan.id && s.group === scan.group);
  const count = others.filter(s => s.boxes.some(b => b.model === model)).length;
  const floor = run?.savedOnly ? 0 : 5;
  const visible = run?.boxes.filter(b => b.score * 100 >= run.cutoff) ?? [];
  function change(value: number) {
    save(previous => ({ ...previous, [model]: { ...run, cutoff: Math.min(100, Math.max(floor, value)) } }));
  }

  const tabs = <>
    <div className="segments review-tabs" aria-label="Detection view">
      <button aria-pressed={!enabled} onClick={() => enable(false)}><Images size={16}/> Saved</button>
      <button aria-pressed={enabled} onClick={() => { fail(false); enable(true); }}><SlidersHorizontal size={16}/> AI review</button>
    </div>
    {enabled && <div className="review-models" aria-label="Detector">
      {models.map(m => <button key={m} aria-pressed={m === model} onClick={() => { fail(false); choose(m); }}>{labels[m]}</button>)}
    </div>}
  </>;
  const controls = enabled && <section className="threshold-panel">
    {error ? <div role="alert">Could not analyse the saved photo. <button onClick={() => fail(false)}>Retry</button></div> :
      !run ? <p role="status">Checking {labels[model].toLowerCase()} on this device…</p> : <>
        <header><div><label htmlFor="cutoff">Minimum confidence</label>
          <small aria-live="polite">{visible.length} of {run.boxes.length} areas shown</small></div>
          <output htmlFor="cutoff">{run.cutoff}%</output></header>
        <div className="threshold-range">
          <button aria-label="Lower threshold by 5 points" disabled={run.cutoff === floor} onClick={() => change(run.cutoff - 5)}><Minus size={18}/></button>
          <input id="cutoff" type="range" min={floor} max={100} step={1} aria-valuetext={run.cutoff + '%'} value={run.cutoff}
            onChange={e => change(e.currentTarget.valueAsNumber)}/>
          <button aria-label="Raise threshold by 5 points" disabled={run.cutoff === 100} onClick={() => change(run.cutoff + 5)}><Plus size={18}/></button>
        </div>
        <div className="threshold-meta"><span>More areas</span>
          <button onClick={() => change(run.baseline)}><RotateCcw size={13}/>{run.savedOnly ? 'Show all' : 'Default ' + run.baseline + '%'}</button>
          <span>Stricter</span></div>
        <p>{run.savedOnly ? 'Saved boxes only. Use the Android app to detect additional areas.' :
          'New pass on the saved photo. Lower thresholds can add false alarms. Saved results stay unchanged.'}</p>
      </>}
  </section>;
  const comparison = enabled && run && <aside className="review-context">
    <strong>{labels[model]} · Other saved photos</strong>
    {others.length ? <><b>{count} / {others.length}</b>
      <progress aria-label="Other photos with this saved flag" value={count} max={others.length}/>
      <p>Same scan mode, original results. Photos may repeat. Neither this count nor confidence tells you how rare a condition is.</p></> :
      <p>No other photos in this mode. Confidence cannot tell you how rare a condition is.</p>}
  </aside>;
  return { enabled, tabs, controls, comparison, ready: !!run, model, visible };
}
