import { useState } from 'react';
import { ScanChat } from './photo-chat';
import { Activity, ArrowRight, CalendarDays, Check, ClipboardList, Clock3, MessageSquare, Sparkles, UserRound, UserRoundCheck } from 'lucide-react';
import { eventLabels, serviceInfo, slots, statusOf, taken, type Case, type State } from './model';
import { findingsFor } from './findings';
import { Empty, Intro, Photo, Primary, Row, Secondary, Section, TextLink } from './ui';
import { CaseReview } from './review';
import { WeekSchedule } from './schedule';
import type { Go, LocalCase, LocalScan, Perform, Role } from './main';

const detailsRoute = (id: string) => 'case-' + id;
const date = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Ho_Chi_Minh' });
const queueTitles = { all: 'All cases', review: 'Awaiting review', booking: 'Awaiting a time offer', callbacks: 'Follow-up due', unassigned: 'Unassigned', attended: 'Visit completed', overdue: 'Waiting over 24 hours' };
type Filter = keyof typeof queueTitles;

const byFilter = (entry: Case, filter: Filter) => {
  switch (filter) {
    case 'review': return entry.stage === 'new' || entry.stage === 'photo';
    case 'booking': return entry.stage === 'booking' && (!entry.appointment || entry.appointment.status === 'cancelled');
    case 'callbacks': return Boolean(entry.callback && entry.callback <= date.format(Date.now()));
    case 'unassigned': return !entry.owner;
    case 'attended': return entry.events.some(event => event.kind === 'attended') || entry.appointment?.status === 'attended';
    case 'overdue': return entry.stage === 'new' && Date.now() - Date.parse(entry.events[0].at) > 86400000;
    default: return true;
  }
};

export function Staff({ role, screen, state, go, perform, localScans, localCases, replyLocalCase }: { role: Exclude<Role,'patient'>; screen: string; state: State; go: Go; perform: Perform; localScans: LocalScan[]; localCases: LocalCase[]; replyLocalCase: (id: string, reply: string) => void }) {
  const [filter, setFilter] = useState<Filter>(role === 'dentist' ? 'review' : 'all');
  const entry = state.cases.find(item => detailsRoute(item.id) === screen);
  const stats = (Object.keys(queueTitles) as Filter[]).map(id => ({
    id, label: queueTitles[id], value: state.cases.filter(item => byFilter(item, id)).length,
  }));
  if (entry) return <StaffCase role={role} entry={entry} state={state} perform={perform} go={go}/>;
  if (screen === 'calendar' || screen.startsWith('calendar/')) {
    const initialDate = slots.find(slot => 'calendar/' + slot.date === screen)?.date;
    return <><Intro title="Weekly calendar">Clinic time · Ho Chi Minh City</Intro>
      <WeekSchedule state={state} initialDate={initialDate} openCase={id => go(detailsRoute(id))}/></>;
  }

  const list = state.cases.filter(item => byFilter(item, filter)).sort((a,b) => Number(b.priority) - Number(a.priority)
    || a.events[0].at.localeCompare(b.events[0].at));
  const photoCases = state.cases.filter(item => item.scenario);
  const attended = photoCases.filter(item => byFilter(item, 'attended')).length;
  const missed = state.cases.filter(item => item.events.some(event => event.kind === 'missed')).length;
  const responseTimes = photoCases.flatMap(item => item.reviewedAt
    ? [Math.max(0, Math.round((Date.parse(item.reviewedAt) - Date.parse(item.events[0].at)) / 60000))] : []);
  const average = responseTimes.length
    ? Math.round(responseTimes.reduce((total, minutes) => total + minutes, 0) / responseTimes.length) + ' min'
    : 'No replies yet';
  return <>
    <Intro title={role === 'dentist' ? 'Review queue' : role === 'reception' ? 'Appointments and follow-up' : 'Clinic overview'}>
      {role === 'dentist' ? 'Review photos, answer questions and suggest next steps.' : role === 'reception' ? 'Offer appointments, record visits and track callbacks.' : 'Track intake, wait times and completed visits.'}
    </Intro>
    <div className="list calendar-shortcut"><Row icon={<CalendarDays size={20}/>} title="Weekly calendar"
      subtitle="View time slots and open a patient’s visit." onClick={() => go('calendar')}/></div>
    {role === 'dentist' && localScans.length > 0 && <Section title="On-device scan inbox">
      <div className="list">{localScans.map(scan => <LocalScanCard key={scan.id} scan={scan}/>)}</div>
    </Section>}
    {role === 'dentist' && localCases.length > 0 && <Section title="Consented local reviews">
      <div className="list">{localCases.map(item => <LocalCaseReviewCard key={item.id} entry={item}
        scan={localScans.find(scan => scan.id === item.scanId)} onReply={reply => replyLocalCase(item.id, reply)}/>)}</div>
    </Section>}
    {role === 'manager' && <section className="metric"><Activity size={22}/><div><strong>{attended}<span> / {photoCases.length}</span></strong>
      <p>Photo cases with a completed visit</p><small>Across all photo cases in this demo.</small></div></section>}
    {role === 'manager' && <dl className="metric-details">
      <div><dt>First response</dt><dd>{average}</dd></div><div><dt>Cases with missed visits</dt><dd>{missed}</dd></div>
    </dl>}
    {role === 'manager' && <Section title="Photo review quality">
      <div className="callout"><p>Across all sample photo cases</p>
        <p>{photoCases.filter(item => item.events.some(event => event.kind === 'photo-request')).length} of {photoCases.length} needed another photo.</p>
        <p>{photoCases.reduce((total, item) => total + findingsFor(item.scenario)
          .filter(finding => item.published?.[finding.id]?.box).length, 0)} detector boxes adjusted in signed reviews.</p>
      </div>
    </Section>}
    <Section title={role === 'manager' ? 'Queues' : 'Filter cases'}>
      <div className="chips">{stats.filter(item => role === 'manager' || (role === 'dentist' ? ['all','review','attended'].includes(item.id)
        : ['all','booking','callbacks','attended'].includes(item.id))).map(item => <button type="button" key={item.id} aria-pressed={filter === item.id}
          onClick={() => setFilter(item.id)}>{item.label} <span>{item.value}</span></button>)}</div>
      {list.length ? <div className="list">{list.map(item => <Row key={item.id} icon={<UserRound size={19}/>} title={item.name}
        subtitle={<>{item.id} · {statusOf(item)}{item.priority && role !== 'reception' ? ' · Priority' : ''}</>}
        onClick={() => go(detailsRoute(item.id))}/>)}</div> : <Empty title="No cases in this queue"/>}
    </Section>
    {role === 'manager' && <Section title="Appointment availability"><div className="list">{slots.map(slot =>
      <Row key={slot.id} icon={<Clock3 size={18}/>} title={slot.day + ' · ' + slot.time}
        subtitle={state.blocked.includes(slot.id) ? 'Closed · Tap to open' : taken(state, slot.id) ? 'Confirmed' : 'Available · Tap to close'}
        onClick={() => { if (!taken(state, slot.id) || state.blocked.includes(slot.id)) perform({ type: 'block', slot: slot.id }); }}/>)}</div></Section>}
  </>;
}

function LocalCaseReviewCard({ entry, scan, onReply }: { entry: LocalCase; scan?: LocalScan; onReply: (reply: string) => void }) {
  const [reply, setReply] = useState(entry.reply);
  const [saved, setSaved] = useState(false);
  return <article className="callout" style={{ display: 'block' }}>
    <strong>{entry.id} · {new Date(entry.createdAt).toLocaleString()}</strong>
    {scan && <div style={{ position: 'relative', marginTop: 10 }}>
      <img src={scan.image} alt="Patient-consented dental photo" style={{ width: '100%', borderRadius: 12 }}/>
      {scan.boxes.map((box, index) => <span key={index} style={{ position: 'absolute', left: `${box.x*100}%`, top: `${box.y*100}%`, width: `${box.w*100}%`, height: `${box.h*100}%`, border: '2px solid #e86f5d', pointerEvents: 'none' }}/>)}</div>}
    <p><strong>Patient question</strong><br/>{entry.question}</p>
    <div className="form local-review-reply">
      <label htmlFor={'local-reply-' + entry.id}>Dentist reply</label>
      <textarea id={'local-reply-' + entry.id} rows={3} value={reply} placeholder="Write a short reply for the patient."
        onChange={event => { setReply(event.target.value); setSaved(false); }}/>
      <button type="button" className="text-link" disabled={!reply.trim()}
        onClick={() => { if (reply.trim()) { onReply(reply.trim()); setSaved(true); } }}>Save reply on this device</button>
    </div>
    {saved && <p role="status">Reply saved. The patient can reopen this case on this device.</p>}
    {!scan && <p role="alert">The linked photo has been removed from local storage.</p>}
  </article>;
}

function LocalScanCard({ scan }: { scan: LocalScan }) {
  const storageKey = 'dentalselfie.dentist-notes.v1';
  const [note, setNote] = useState(() => { try { return JSON.parse(localStorage.getItem(storageKey) || '{}')[scan.id] ?? ''; } catch { return ''; } });
  const [saved, setSaved] = useState(false);
  return <article className="callout" style={{ display: 'block' }}>
    <strong>{scan.group === 'disease' ? 'Dental health' : 'Smile alignment'} · {new Date(scan.createdAt).toLocaleString()}</strong>
    <div style={{ position: 'relative', marginTop: 10 }}><img src={scan.image} alt="Locally analyzed patient photo" style={{ width: '100%', borderRadius: 12 }}/>
      {scan.boxes.map((box, i) => <span key={i} aria-label={`${box.label} ${Math.round(box.score*100)}%`} style={{ position: 'absolute', left: `${box.x*100}%`, top: `${box.y*100}%`, width: `${box.w*100}%`, height: `${box.h*100}%`, border: '2px solid #e86f5d', pointerEvents: 'none' }}/>)}</div>
    <ul>{scan.boxes.map((box, i) => <li key={i}>{box.label} · {Math.round(box.score*100)}% model score</li>)}</ul>
    <ScanChat photo={scan.image} boxes={scan.boxes}/>
    <label>Dentist note<textarea rows={2} value={note} onChange={event => { setNote(event.target.value); setSaved(false); }}/></label>
    <button type="button" className="text-link" onClick={() => { try { const all = JSON.parse(localStorage.getItem(storageKey) || '{}'); all[scan.id] = note; localStorage.setItem(storageKey, JSON.stringify(all)); setSaved(true); } catch { setSaved(false); } }}>Save local note</button>
    {saved && <p role="status">Note saved on this device.</p>}
  </article>;
}

function StaffCase({ role, entry, state, perform, go }: { role: Exclude<Role,'patient'>; entry: Case; state: State; perform: Perform; go: Go }) {
  const [slot, setSlot] = useState('');
  const [hint, setHint] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [draft, setDraft] = useState(entry.draft?.text ?? entry.proposal?.text ?? '');
  const [price, setPrice] = useState(entry.draft?.fee ?? entry.proposal?.fee ?? 'VND 500,000');
  const [care, setCare] = useState(entry.draft?.care ?? entry.proposal?.care ?? '');
  const [draftSaved, setDraftSaved] = useState(Boolean(entry.draft));
  const [owner, setOwner] = useState(entry.owner);
  const [priority, setPriority] = useState(entry.priority);
  const available = slots.filter(item => !taken(state, item.id, entry.id));
  const bookedSlot = slots.find(item => item.id === entry.appointment?.slot);
  const selectedSlot = available.find(item => item.id === slot);
  const canOffer = entry.stage === 'booking' && (!entry.appointment || entry.appointment.status === 'cancelled' || entry.appointment.status === 'offered');
  return <>
    <Intro title={entry.name}>{entry.id} · {statusOf(entry)}</Intro>
    {role === 'dentist' && bookedSlot && <div className="list calendar-shortcut"><Row icon={<CalendarDays size={20}/>}
      title={bookedSlot.day + ', ' + bookedSlot.time} subtitle="View in weekly calendar" onClick={() => go('calendar/' + bookedSlot.date)}/></div>}
    {role !== 'dentist' && <div className="callout"><ClipboardList size={20}/><div><strong>{serviceInfo(entry.service)?.title ?? entry.service}</strong><p>Preferred contact: {entry.contact.toLowerCase()}</p></div></div>}
    {role === 'dentist' && entry.scenario && <CaseReview entry={entry} perform={perform}/>}
    {role === 'dentist' && !entry.scenario && <Section title="Patient question">
      <p className="callout">{entry.concern}</p>
      <form className="form" onSubmit={event => {
        event.preventDefault();
        const reply = String(new FormData(event.currentTarget).get('reply')).trim();
        if (reply) perform({ type: 'review', id: entry.id, reply, requestPhoto: false });
      }}><label>Your reply<textarea name="reply" required defaultValue={entry.reply}/></label>
        <Primary>Sign and send reply</Primary></form>
    </Section>}
    {(role === 'manager' || role === 'dentist') && <Section title="Assignment">
      <form className="form" onSubmit={event => { event.preventDefault(); perform({ type: 'assign', id: entry.id, owner, priority }); }}>
        <label>Case owner<select value={owner} onChange={event => setOwner(event.target.value)}><option value="">Unassigned</option><option>Dr. Thanh An</option><option>Dr. Gia Hân</option><option>Mai, reception</option></select></label>
        <label className="check"><input type="checkbox" checked={priority} onChange={event => setPriority(event.target.checked)}/> Prioritize this case</label>
        <Primary>Save assignment</Primary>
      </form>
    </Section>}
    {role === 'dentist' && entry.appointment?.status === 'attended' && <Section title="Treatment options and estimate">
      {entry.proposal?.decision && <div className="callout"><strong>{{ accepted: 'Patient accepted', deferred: 'Patient is considering', declined: 'Patient declined' }[entry.proposal.decision]}</strong></div>}
      <form className="form" onSubmit={event => {
        event.preventDefault();
        if (draft.trim() && price.trim() && perform({ type: 'proposal', id: entry.id, text: draft.trim(), fee: price.trim(), care: care.trim() })) setDraftSaved(false);
      }}>
        <div className="field"><label htmlFor="estimate-text">Treatment options</label><textarea id="estimate-text" value={draft}
          onChange={event => {setDraft(event.target.value);setDraftSaved(false);}} required
          placeholder="Describe the options discussed at the visit."/></div>
        <label>Sample estimate<input value={price} onChange={event => {setPrice(event.target.value);setDraftSaved(false);}} required/></label>
        <label>Aftercare instructions<textarea value={care} onChange={event => {setCare(event.target.value);setDraftSaved(false);}} placeholder="Enter the instructions you discussed with the patient."/></label>
        <Secondary onClick={() => {
          if (perform({ type: 'draft', id: entry.id, text: draft, fee: price, care })) setDraftSaved(true);
        }}>Save draft</Secondary>
        {draftSaved && <div className="callout" role="status">Draft saved for the dentist.</div>}
        <Primary>Sign and send proposal</Primary>
      </form>
    </Section>}
    {role === 'reception' && <Section title="Schedule a visit">
      <div className="callout"><CalendarDays size={20}/><div><strong>{statusOf(entry)}</strong>
        {bookedSlot && <p>{bookedSlot.day} · {bookedSlot.time}</p>}</div></div>
      {canOffer && <form className="form" onSubmit={event => {
        event.preventDefault();
        if (selectedSlot) perform({ type: 'offer', id: entry.id, slot: selectedSlot.id });
      }}>
        <WeekSchedule state={state} picker={{ caseId: entry.id, value: slot, select: setSlot }}/>
        <Primary disabled={!selectedSlot}>{selectedSlot ? 'Offer ' + selectedSlot.day + ', ' + selectedSlot.time : 'Choose a time to offer'}</Primary>
      </form>}
      {entry.appointment?.status === 'confirmed' && <div className="actions">
        <Primary onClick={() => perform({ type: 'attendance', id: entry.id, attended: true })}><UserRoundCheck size={19}/> Mark visit completed</Primary>
        <Secondary onClick={() => perform({ type: 'attendance', id: entry.id, attended: false })}>Mark missed visit</Secondary>
      </div>}
    </Section>}
    {role === 'reception' && <Section title="Follow-up">
      {entry.proposal?.decision === 'declined' ? <Empty title="Patient declined the proposal"/> : <>
        <TextLink onClick={() => setHint(!hint)}>Suggest a message <Sparkles size={15}/></TextLink>
        {hint && <div className="callout"><p>Preferred contact: {entry.contact.toLowerCase()}.</p>
          {canOffer ? available.slice().sort((a, b) => Number(b.time >= '18:00' && entry.contact === 'After 18:00') -
            Number(a.time >= '18:00' && entry.contact === 'After 18:00')).slice(0, 2).map(item =>
            <TextLink key={item.id} onClick={() => setSlot(item.id)}>Select {item.day}, {item.time}</TextLink>)
            : <p>Check the appointment status before sending a follow-up.</p>}
        </div>}
        <form className="form" onSubmit={event => {
          event.preventDefault(); const fields = new FormData(event.currentTarget);
          perform({ type: 'callback', id: entry.id, date: String(fields.get('date')) });
        }}><label>Callback date<input name="date" type="date" defaultValue={entry.callback}/></label>
          <Primary><Check size={18}/> Save callback date</Primary>
          {entry.callback && <Secondary onClick={() => perform({ type: 'callback', id: entry.id, date: '' })}>Clear callback reminder</Secondary>}
        </form>
      </>}
    </Section>}
    {role !== 'reception' && entry.messages.length > 0 && <Section title="Patient questions"><ul className="messages">{entry.messages.map((message,i) => <li key={i}><MessageSquare size={16}/> {message}</li>)}</ul></Section>}
    {role !== 'dentist' && <Section title="History"><TextLink onClick={() => setExpanded(!expanded)}>{expanded ? 'Hide history' : 'Show history'}</TextLink>
      {expanded && <ol className="timeline">{entry.events.slice().reverse().map((item,i) => <li key={i}><strong>{eventLabels[item.kind]}</strong></li>)}</ol>}</Section>}
  </>;
}
