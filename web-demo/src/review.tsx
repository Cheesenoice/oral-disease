import { useState } from 'react';
import { ArrowRight, Layers, Sparkles } from 'lucide-react';
import { ChatSheet } from './chat-sheet';
import { describeArea } from './chat-evidence';
import { answerAboutFinding, sampleThreshold } from './finding-assistant';
import { findingsFor, reviseAreas, retakeGuides, type Box, type Retake, type Revisions } from './findings';
import { eventLabels, type Case } from './model';
import type { Perform } from './main';
import { media, Photo, Primary, Secondary, Section, TextLink } from './ui';

export function CaseReview({ entry, perform }: { entry: Case; perform: Perform }) {
  const scenario = entry.scenario!;
  const [selected, setSelected] = useState(entry.reviewDraft?.areaId ?? entry.areaQuestions?.at(-1)?.areaId ?? entry.areaId ?? 'front-1');
  const [tab, setTab] = useState('Findings');
  const [image, setImage] = useState<'boxes' | 'original' | 'extra'>('boxes');
  const [note, setNote] = useState(entry.reviewDraft?.note ?? entry.reply);
  const [preview, setPreview] = useState(false);
  const [retake, setRetake] = useState<Retake>(entry.retake ?? 'front');
  const [added, setAdded] = useState(entry.reviewDraft?.observation ?? Boolean(entry.publishedObservation));
  const [revisions, setRevisions] = useState<Revisions>(entry.reviewDraft?.revisions ?? entry.published ?? {});
  const [editing, setEditing] = useState(false);
  const [showMap, setShowMap] = useState(false);
  const [opacity, setOpacity] = useState(.65);
  const [showBrief, setShowBrief] = useState(false);
  const [notice, setNotice] = useState('');
  const areas = reviseAreas(findingsFor(scenario, added), revisions);
  const active = areas.find(area => area.id === selected);
  const original = findingsFor(scenario).find(area => area.id === selected);
  const mapAvailable = scenario === 'alignment' && original?.number === 2;
  const latestQuestion = entry.areaQuestions?.at(-1);

  function select(id: string) {
    setSelected(id);
    setTab('Findings');
    setImage('boxes');
    setEditing(false);
    setShowMap(false);
    setPreview(false);
  }

  function send(requestPhoto: boolean) {
    const reply = requestPhoto ? retakeGuides[retake] : note.trim();
    if (!reply) return;
    if (perform({ type: 'review', id: entry.id, reply, requestPhoto,
      areaId: active?.id, retake, revisions, observation: added })) {
      setPreview(false);
      setNotice(requestPhoto ? 'Photo request sent.' : 'Signed reply sent.');
    }
  }

  return <div className="review-workspace">
    <div className="callout review-question" id="patient-source" tabIndex={-1}>
      <strong>Patient concern</strong><p>{latestQuestion?.text ?? entry.concern}</p>
      {active && (entry.areaId || latestQuestion) && <span className="attachment">
        Patient selected Area {areas.find(area => area.id === (latestQuestion?.areaId ?? entry.areaId))?.number ?? '—'}
      </span>}
    </div>
    <Photo scenario={scenario} selected={selected} onSelect={select} original={image === 'original'}
      areas={areas} extra={image === 'extra'}
      attribution={showMap && mapAvailable && original ? { opacity, area: original } : undefined}/>
    <div className="segments image-modes" aria-label="Photo view">
      <button type="button" aria-pressed={image === 'boxes'} onClick={() => setImage('boxes')}>Boxes</button>
      <button type="button" aria-pressed={image === 'original'} onClick={() => setImage('original')}>Original</button>
      {entry.views > 1 && <button type="button" aria-pressed={image === 'extra'} onClick={() => setImage('extra')}>Supplemental crop</button>}
    </div>
    <div className="segments review-tabs" aria-label="Case review panel">{['Findings', 'Assistant', 'History'].map(item =>
      <button key={item} type="button" aria-pressed={tab === item} onClick={() => setTab(item)}>{item}</button>)}</div>
    {tab === 'Findings' && <>
      <div className="chips">{areas.map(area => <button key={area.id} type="button" aria-pressed={selected === area.id}
        onClick={() => select(area.id)}>Area {area.number}</button>)}</div>
      {active ? <section className="inspector" aria-label="Finding details">
        <div className="finding-heading"><div><small>Area {active.number}</small><h2>{active.label}</h2></div>
          {active.score !== undefined && <div className="score" title="How strongly this detector scored this region"><small>Model confidence</small><strong>{active.score.toFixed(2)}</strong></div>}</div>
        <p className="finding-state">{revisions[selected]?.decision ?? (entry.removed.includes(active.number - 1) ? 'Dismissed in earlier review' : 'Awaiting review')}</p>
        <div className="chips">
          <button type="button" onClick={() => {setRevisions({ ...revisions, [selected]: { ...revisions[selected], decision: 'kept' } });setPreview(false);}}>Keep</button>
          <button type="button" onClick={() => setEditing(!editing)}>Adjust box</button>
          <button type="button" onClick={() => {setRevisions({ ...revisions, [selected]: { ...revisions[selected], decision: 'dismissed' } });setPreview(false);}}>Dismiss</button>
        </div>
        {editing && <BoxEditor key={active.id} box={active.box} save={box => {
          setRevisions({ ...revisions, [selected]: { ...revisions[selected], box } });setEditing(false);setPreview(false);
        }} undo={() => {
          setRevisions({ ...revisions, [selected]: { ...revisions[selected], box: undefined } });setEditing(false);setPreview(false);
        }}/>}
        <details><summary>Model details</summary><dl className="evidence-details">
          <dt>Source</dt><dd>{active.detector}{active.score !== undefined && ' · Demo fixture v1'}</dd>
          {active.score !== undefined && <><dt>Threshold</dt><dd>{sampleThreshold.toFixed(2)} (fixture)</dd></>}
          <dt>Photo</dt><dd>Front sample · 960 × 640 px</dd>
          <dt>Box</dt><dd>{active.box.map(value => Math.round(value * 100) + '%').join(', ')}</dd>
        </dl></details>
        <details><summary><Layers size={15}/> Attribution</summary>{mapAvailable ? <>
          <p>Illustrative overlay</p>
          <label className="check"><input type="checkbox" checked={showMap} onChange={event => {
            setShowMap(event.target.checked); if (event.target.checked) setImage('boxes');
          }}/> Show illustrative overlay</label>
          {showMap && <label className="opacity">Opacity <input type="range" min="0" max="1" step=".05" value={opacity}
            onChange={event => setOpacity(Number(event.target.value))}/></label>}
        </> : <p>Attribution unavailable for this finding.</p>}</details>
        <ChatSheet photo={media('mouth')} key={active.id + ':' + active.box.join(',')} title="Ask AI about this finding" subject="finding"
          detections={[describeArea(active, active.number - 1)]}
          context={'Demo area ' + active.number + ': ' + active.label + ', model score ' + (active.score ?? 'unavailable')}
          prompts={[
            'Why is this region marked?',
            active.score === undefined ? 'What is the source of this box?' : 'What does the confidence score mean?',
            'Where is the box?',
            ...(mapAvailable ? ['Explain the heatmap'] : []),
          ]}
          answerQuestion={question => answerAboutFinding(question, { active, original, mapAvailable })}
          source={<>
            <div className="chat-region-thumb">
              <img src={media('mouth')} alt={'Sample photo showing Area ' + active.number}/>
              <span aria-hidden="true" style={{ left: active.box[0] * 100 + '%', top: active.box[1] * 100 + '%',
                width: active.box[2] * 100 + '%', height: active.box[3] * 100 + '%' }}/>
            </div>
            <div><strong>Area {active.number} · {active.label}</strong>
              <p>{active.score === undefined ? 'Added by dentist' : 'Model confidence ' + active.score.toFixed(2)} · Demo</p></div>
          </>}/>
      </section> : <div className="callout">No detector boxes to review on this photo.</div>}
      {!added && <TextLink onClick={() => {setAdded(true);select('front-dentist');}}>Add observation</TextLink>}
    </>}
    {tab === 'Assistant' && <Section title="Case brief">
      <TextLink onClick={() => setShowBrief(!showBrief)}><Sparkles size={16}/> {showBrief ? 'Hide brief' : 'Generate sample brief'}</TextLink>
      {showBrief && <div className="assistant-brief">
        <strong>Patient concern</strong><p>{latestQuestion?.text ?? entry.concern}</p>
        <TextLink onClick={() => document.getElementById('patient-source')?.focus()}>Open patient question</TextLink>
        <strong>Available evidence</strong><p>{entry.views} sample photo(s). {areas.length} marked area(s).</p>
        {areas.map(area => <TextLink key={area.id} onClick={() => select(area.id)}>Open Area {area.number}</TextLink>)}
        <strong>Still needed</strong><p>{areas.some(area => !revisions[area.id]?.decision) ? 'Review the pending areas and choose a next step.' : 'Check the draft against the reviewed findings.'}</p>
      </div>}
    </Section>}
    {tab === 'History' && <Section title="Review history"><ol className="timeline">
      {entry.events.slice().reverse().map((event, index) => <li key={index}>{eventLabels[event.kind]}</li>)}
      <li>Original detector output · {findingsFor(scenario).length} regions</li>
    </ol>{entry.signedReviews?.slice().reverse().map((review, index) => <details key={index}>
      <summary>Signed review · {new Date(review.at).toLocaleString('en-GB', { timeZone: 'Asia/Ho_Chi_Minh' })}</summary>
      {Object.entries(review.revisions).map(([id, revision]) =>
        <p key={id}>Area {areas.find(area => area.id === id)?.number} · {revision.decision ?? 'Adjusted'}{revision.box && ' · Box updated'}</p>)}
    </details>)}</Section>}
    <Section title="Reply and next step">
      <div className="form">
        <TextLink onClick={() => {
          setNote('Thank you for sharing your photo. ' + (active && revisions[selected]?.decision === 'kept'
            ? 'We can review Area ' + active.number + ' with you at a visit. '
            : '') + 'You can request a visit to discuss your concern and the next steps.');
          setPreview(false);
        }}><Sparkles size={16}/> Draft a reply</TextLink>
        <label>Dentist’s reply<textarea rows={3} placeholder="Explain the findings and next steps…" value={note} onChange={event => {setNote(event.target.value);setPreview(false);}} maxLength={1000}/></label>
        <TextLink onClick={() => {
          if (perform({ type: 'reviewDraft', id: entry.id, note, revisions, observation: added, areaId: active?.id })) setNotice('Review draft saved.');
        }}>Save review draft</TextLink>
        {preview ? <><div className="callout"><strong>Patient preview</strong><p>{note}</p></div>
          <Primary onClick={() => send(false)}>Sign and send reply <ArrowRight size={18}/></Primary></>
          : <Primary disabled={!note.trim()} onClick={() => setPreview(true)}>Preview reply</Primary>}
        <details><summary>Request another photo</summary>
          <label>Capture reason<select value={retake} onChange={event => setRetake(event.target.value as Retake)}>
            <option value="front">Need a front view</option><option value="glare">Glare obscures the gumline</option><option value="blur">Photo is blurred</option>
          </select></label>
          <div className="callout">{retakeGuides[retake]}</div>
          <Secondary onClick={() => send(true)}>Send photo request</Secondary>
        </details>
        {notice && <div role="status" className="callout">{notice}</div>}
      </div>
    </Section>
  </div>;
}

function BoxEditor({ box, save, undo }: { box: Box; save: (box: Box) => void; undo: () => void }) {
  const [values, setValues] = useState<number[]>(box.map(value => Math.round(value * 100)));
  const [left, top, width, height] = values;
  const valid = values.every(value => Number.isFinite(value) && value >= 0)
    && width > 0 && height > 0 && left + width <= 100 && top + height <= 100;
  return <div className="form box-edit">
    <div className="box-fields">{['Left', 'Top', 'Width', 'Height'].map((label, index) => <label key={label}>{label} (%)
      <input type="number" min="0" max="100" value={values[index]} onChange={event => setValues(values.map((value, position) =>
        position === index ? Number(event.target.value) : value))}/>
    </label>)}</div>
    {!valid && <p role="alert">Keep the entire box inside the photo.</p>}
    <Primary disabled={!valid} onClick={() => save([left / 100, top / 100, width / 100, height / 100])}>Save adjustment</Primary>
    <Secondary onClick={undo}>Restore original box</Secondary>
  </div>;
}
