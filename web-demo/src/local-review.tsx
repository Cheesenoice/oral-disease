import { useRef, useState } from 'react';
import { Check, ChevronRight, MessageCircle, NotebookPen, Save, ZoomIn, ZoomOut } from 'lucide-react';
import type { LocalCase, LocalScan } from './main';
import { ScanChat } from './photo-chat';
import { Intro } from './ui';
import { isFlagged, SecondOpinion, useThresholdReview } from './threshold-review';
import './local-review.css';

type Review = { scan?: LocalScan; request?: LocalCase };
const title = (scan?: LocalScan) => !scan ? 'Photo unavailable' : scan.group === 'disease' ? 'Dental health' : 'Smile alignment';
const date = (stamp: number) => new Date(stamp).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
const names: Record<string, string> = {
  caries: 'Possible caries', calculus: 'Possible calculus', gingiva: 'Gum area to review',
  crowding: 'Crowding', spacing: 'Spacing',
};
const percent = (v: number) => (v * 100).toFixed(1) + '%';
const storageKey = 'dentalselfie.dentist-notes.v1';

export function ScanRow({ scan, request, open }: Review & { open: () => void }) {
  return <button type="button" className="row scan-row" onClick={open}>
    {scan && <img src={scan.image} alt=""/>}
    <span className="row-text">
      <strong>{title(scan)} {request && <small>{request.reply ? 'Replied' : 'New'}</small>}</strong>
      <small>{request ? request.id + ' · ' : ''}{date(request?.createdAt ?? scan!.createdAt)}</small>
      {scan && <b>{scan.boxes.length} {scan.boxes.length === 1 ? 'area' : 'areas'} · View details</b>}
      {scan && isFlagged(scan.id) && <small className="flag-label">Second opinion</small>}
    </span>
    <ChevronRight size={18} className="muted"/>
  </button>;
}

function ScanInspector({ scan, scans }: { scan: LocalScan; scans: LocalScan[] }) {
  const review = useThresholdReview(scan, scans);
  return <>
    {review.tabs}
    <ScanViewer key={review.enabled ? review.model : 'saved'} scan={scan} review={review}/>
    <SecondOpinion id={scan.id}/>
  </>;
}

function ScanViewer({ scan, review }: { scan: LocalScan; review: ReturnType<typeof useThresholdReview> }) {
  const [selected, select] = useState(0);
  const [original, hide] = useState(false);
  const [zoom, magnify] = useState(false);
  const scores = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ width: 0, height: 0 });
  const boxes = review.enabled ? review.visible : scan.boxes;
  const index = selected < boxes.length ? selected : 0;
  const active = boxes[index];
  const scale = zoom && active ? Math.min(4, Math.max(1, .72 / Math.max(active.w, active.h))) : 1;
  const origin = (center: number) => Math.max(1-scale, Math.min(0, .5 - center*scale)) * 100 + '%';
  const transform = active && zoom ? 'translate(' + origin(active.x + active.w/2) + ', ' +
    origin(active.y + active.h/2) + ') scale(' + scale + ')' : undefined;
  function focus(i: number) {
    select(i);
    hide(false);
    const list = scores.current;
    const row = list?.children[i];
    if (list && row) {
      const offset = row.getBoundingClientRect().top - list.getBoundingClientRect().top;
      if (offset < 0 || offset + row.clientHeight > list.clientHeight) {
        list.scrollTop += offset - (list.clientHeight - row.clientHeight) / 2;
      }
    }
  }
  return <>
    <figure className="photo local-detection-photo scan-inspect">
      <div style={{ transform, transformOrigin: 'top left' }}>
        <img src={scan.image} alt="Saved scan for review" onLoad={e =>
          setSize({ width: e.currentTarget.naturalWidth, height: e.currentTarget.naturalHeight })}/>
        {!original && boxes.map((box, i) => <button key={i} type="button" data-model={box.model}
          aria-label={'Select Area ' + (i+1) + ' on photo'} aria-pressed={i === index}
          className={'finding-box' + (i === index ? ' chosen' : '')}
          style={{ left: box.x*100+'%', top: box.y*100+'%', width: box.w*100+'%', height: box.h*100+'%' }}
          onClick={() => focus(i)}><span style={{ transform: 'scale(' + 1/scale + ')', transformOrigin: 'top left' }}>{review.enabled && 'R'}{i+1}</span></button>)}
      </div>
    </figure>
    {review.controls}
    {active ? <>
      <div className="segments scan-modes" aria-label="Photo view">
        <button aria-pressed={!original} onClick={() => hide(false)}>Boxes</button>
        <button aria-pressed={original} onClick={() => hide(true)}>Original</button>
        <button aria-pressed={zoom} onClick={() => magnify(!zoom)}>
          {zoom ? <><ZoomOut size={15}/> Reset</> : <><ZoomIn size={15}/> Zoom</>}
        </button>
      </div>
      <section className="inspector scan-scores" aria-label="Finding details">
        <div className="finding-heading"><div><small>Area {index+1} of {boxes.length}</small>
          <h2>{names[active.model] ?? active.label}</h2></div>
          <div className="score"><small>Model confidence</small><strong>{percent(active.score)}</strong></div>
        </div>
        <p>{review.enabled ? 'Review numbers apply only to this preview.' : 'Tap a box or a score to inspect its location.'}</p>
        <div className="scan-bars" ref={scores}>
          {boxes.map((b,i) => <button type="button" key={i} aria-pressed={i === index} onClick={() => focus(i)}>
            <b>{review.enabled && 'R'}{i+1}</b><span>{names[b.model] ?? b.label}<progress aria-label="Detector confidence" max={1} value={b.score}/></span>
            <strong>{percent(b.score)}</strong>
          </button>)}
        </div>
        <details><summary>Model details</summary><dl className="evidence-details">
          <dt>Detector</dt><dd>{active.model}</dd>
          <dt>{review.enabled ? 'Review score' : 'Stored score'}</dt><dd>{active.score.toFixed(4)}</dd>
          {!!size.width && <>
            <dt>Photo</dt><dd>{size.width} × {size.height} px</dd>
            <dt>Box origin</dt><dd>x {Math.round(active.x * size.width)}, y {Math.round(active.y * size.height)} px</dd>
            <dt>Box size</dt><dd>{Math.round(active.w * size.width)} × {Math.round(active.h * size.height)} px</dd>
          </>}
        </dl></details>
        <small>Confidence reflects detector output only. It does not measure disease severity or probability.</small>
      </section>
    </> : review.enabled ? review.ready && <p className="callout">No areas at this threshold. This does not rule out a condition.</p>
      : <p className="callout">No areas were marked. This scan cannot rule out a dental condition.</p>}
    {review.comparison}
    {!review.enabled && <ScanChat role="dentist" scanId={scan.id} photo={scan.image} boxes={boxes} selected={active ? index : undefined}/>}
  </>;
}

function ReviewEditor({ kind, value, change, save, feedback }: {
  kind: 'reply' | 'note'; value: string; change: (text: string) => void; save: () => void; feedback: string;
}) {
  const reply = kind === 'reply';
  const id = 'local-' + kind;
  const saved = feedback && !feedback.startsWith('Could');
  return <section className={'review-editor editor-' + kind}>
    <header>
      <span>{reply ? <MessageCircle size={19}/> : <NotebookPen size={19}/>}</span>
      <div><label htmlFor={id}>{reply ? 'Patient reply' : 'Dentist note'}</label>
        <small id={id + '-hint'}>{reply ? 'Visible to the patient on this device' : 'For your records only'}</small></div>
    </header>
    <textarea id={id} rows={3} value={value} aria-describedby={id + '-hint'}
      placeholder={reply ? 'Explain the findings and next steps…' : 'Record observations and follow-up plans…'}
      onChange={event => change(event.target.value)}/>
    <footer>
      <small role="status" className={feedback && !saved ? 'save-error' : ''}>
        {saved ? <><Check size={15}/> Saved</> : feedback || value.length + ' characters'}
      </small>
      <button type="button" onClick={save} disabled={reply && !value.trim()}
        aria-label={reply ? 'Save reply on this device' : 'Save local note'}>
        <Save size={15}/> {reply ? 'Save reply' : 'Save note'}
      </button>
    </footer>
  </section>;
}

export function LocalReview({ scan, scans, request, onReply }: Review & { scans: LocalScan[]; onReply: (text: string) => void }) {
  const [reply, setReply] = useState(request?.reply ?? '');
  const [sent, setSent] = useState(false);
  const [note, setNote] = useState(() => {
    try { return scan ? JSON.parse(localStorage.getItem(storageKey) || '{}')[scan.id] ?? '' : ''; }
    catch { return ''; }
  });
  const [saved, setSaved] = useState('');
  function saveNote() {
    if (!scan) return;
    try {
      const all = JSON.parse(localStorage.getItem(storageKey) || '{}');
      all[scan.id] = note;
      localStorage.setItem(storageKey, JSON.stringify(all));
      setSaved('Note saved on this device.');
    } catch { setSaved('Could not save this note on the device.'); }
  }
  return <div className="local-review">
    <Intro title={title(scan)}>{request ? request.id : 'On-device scan'} · {date(scan?.createdAt ?? request!.createdAt)}</Intro>
    {request && <div className="callout review-question"><strong>Patient question</strong><p>{request.question}</p></div>}
    {scan ? <ScanInspector key={scan.id} scan={scan} scans={scans}/> : <p role="alert">The linked photo has been removed from local storage.</p>}
    {request && <ReviewEditor kind="reply" value={reply} feedback={sent ? 'Saved' : ''}
      change={text => {setReply(text); setSent(false);}} save={() => {onReply(reply.trim()); setSent(true);}}/>}
    {scan && <ReviewEditor kind="note" value={note} feedback={saved}
      change={text => {setNote(text); setSaved('');}} save={saveNote}/>}
  </div>;
}
