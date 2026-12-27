import { lazy, Suspense, useId, useRef, useState, type ReactNode } from 'react';
import { EvidencePanel } from './evidence-panel';
import './evidence.css';
import { ArrowUpRight, Send, Trash2, X } from 'lucide-react';
import { ToothFairy } from './ui';
import { emptySession, parseReply, retrieve, type Detection, type Session } from './chat-evidence';
import { Answer, type Tooltip } from './chat-answer';
import { library } from './dental-library';
const Reader = lazy(() => import('./evidence-reader'));
declare global {
  interface Window {
    DentalChat?: { loadChat(scope: string): string; saveChat(scope: string, json: string): boolean;
      settings(): void; configured(): boolean; ask(id: string, text: string, jpeg: string): boolean };
    onDentalChat?: (id: string, answer: string) => void;
  }
}

async function preparePhoto(src: string) {
  const image = new Image();
  image.src = src;
  await image.decode();
  const scale = Math.min(1, 1280 / Math.max(image.naturalWidth, image.naturalHeight));
  const canvas = document.createElement('canvas');
  canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
  canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error();
  ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
  const jpeg = canvas.toDataURL('image/jpeg', 0.88).split(',')[1];
  if (!jpeg || jpeg.length > 4000000) throw new Error();
  return jpeg;
}

type Props = {
  title: string;
  context?: string;
  photo?: string;
  detections?: Detection[];
  scope?: string;
  subject: 'photo' | 'finding';
  source: ReactNode;
  prompts: string[];
  answerQuestion: (question: string) => string;
  triggerDetail?: string;
  onAskDentist?: (question: string) => void;
};

export function ChatSheet({ title, subject, source, prompts, answerQuestion, triggerDetail, onAskDentist, context, photo, detections = [], scope }: Props) {
  const questionId = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const transcript = useRef<HTMLDivElement>(null);
  const [question, setQuestion] = useState('');
  const [session, setSession] = useState<Session>(emptySession);
  const { memory, turns } = session;
  const [tip, setTip] = useState<Tooltip>();
  const [showEvidence, setShowEvidence] = useState(false);
  const [selected, setSelected] = useState<number>();
  const [reading, setReading] = useState<string>();
  const backTo = useRef<HTMLElement | null>(null);
  function read(id: string) {
    setTip(undefined);
    backTo.current = document.activeElement as HTMLElement | null;
    setReading(id);
  }
  function closeReader() {
    setReading(undefined);
    requestAnimationFrame(() => { backTo.current?.focus({ preventScroll: true }); setTip(undefined); });
  }
  const [confirmClear, setConfirmClear] = useState(false);
  const [storageError, setStorageError] = useState('');
  const [error, setError] = useState('');
  const [failedUpload, setFailedUpload] = useState(false);
  const [pending, setPending] = useState('');
  const bridge = window.DentalChat;
  const loaded = useRef(false);
  const scroll = () => requestAnimationFrame(() => {
    if (transcript.current) transcript.current.scrollTop = transcript.current.scrollHeight;
  });
  function openChat() {
    if (!loaded.current && scope && bridge) {
      try {
        const raw = bridge.loadChat(scope);
        if (raw) {
          const saved = JSON.parse(raw);
          if (!Array.isArray(saved.turns) || !Array.isArray(saved.topics) || !saved.memory) throw new Error();
          setSession(saved);
        }
      } catch { setStorageError('Saved chat unavailable. Clear this chat to start again.'); }
      loaded.current = true;
    }
    dialog.current?.showModal();
    scroll();
  }
  function clearChat() {
    if (scope && bridge && !bridge.saveChat(scope, '')) {
      setStorageError('Could not clear saved chat.');
      return;
    }
    setStorageError('');
    setSession(emptySession());
    setShowEvidence(false);
    setSelected(undefined);
    setConfirmClear(false);
    setFailedUpload(false);
    setError('');
    setQuestion('');
  }
  async function ask(text: string) {
    const query = text.trim();
    if (!query || pending || (storageError && !memory)) return;
    const retrieval = retrieve(query, detections, context, session.topics);
    setSelected(undefined);
    setConfirmClear(false);
    setTip(undefined);
    if (!bridge) {
      setQuestion('');
      const card = library.find(c => c.id === retrieval.evidence[0]?.id);
      const parts = [{ text: 'Offline guide · ' + answerQuestion(query) }];
      const cite = card && !retrieval.areas.length && !/score|confidence|marked/i.test(query);
      setSession({ topics: retrieval.topics, turns: [...turns, { question: query, areas: retrieval.areas, trace: retrieval.trace,
        parts: cite ? [...parts, { card: card.id, text: card.en }] : parts }].slice(-40) });
      scroll();
      return;
    }
    if (!bridge.configured()) { setQuestion(query); bridge.settings(); return; }
    const upload = Boolean(photo && !memory);
    setPending(query);
    setQuestion('');
    setError('');
    scroll();
    function fail(message: string) {
      setError(message);
      setPending('');
      setQuestion(query);
    }
    let jpeg = '';
    if (upload && photo) {
      try { jpeg = await preparePhoto(photo); }
      catch { fail('Could not prepare the photo. Please reopen this scan.'); return; }
      if (!dialog.current?.open) { setPending(''); setQuestion(query); return; }
    }
    const id = String(Date.now());
    const receive = (replyId: string, answer: string) => {
      if (replyId !== id) return;
      clearTimeout(timer);
      if (window.onDentalChat === receive) delete window.onDentalChat;
      try {
        const next = parseReply(answer, query, session, detections, retrieval);
        setSession(next);
        setPending('');
        setFailedUpload(false);
        if (scope) {
          const ok = bridge.saveChat(scope, JSON.stringify(next));
          setStorageError(ok ? '' : 'Chat available for this visit only. Device storage failed.');
        }
        scroll();
      } catch {
        setFailedUpload(upload);
        fail(answer.startsWith('{') ? 'Incomplete analysis. Please retry.' : answer);
      }
    };
    const payload = JSON.stringify({ focus: context, detectorResults: detections, context: memory ?? null,
      locationAreas: retrieval.areas, evidence: retrieval.evidence,
      history: turns.slice(-10).map(t => ({ question: t.question, answer: t.parts.map(p => p.text).join(' ') })), question: query });
    const timer = setTimeout(() => receive(id, 'Request timed out. Please retry.'), 55000);
    if (!bridge.ask(id, payload, jpeg)) {
      clearTimeout(timer);
      fail('Chat is busy or the request is too large. Try again shortly.');
      return;
    }
    window.onDentalChat = receive;
    scroll();
  }

  const rect = tip?.anchor.getBoundingClientRect();
  return <>
    <button ref={trigger} type="button" className={triggerDetail ? 'help-option ai-option' : 'btn secondary ask-photo'} onClick={openChat}>
      {triggerDetail ? <>
        <ToothFairy wave/>
        <span><strong>Ask AI</strong><small>{triggerDetail}</small></span>
        <ArrowUpRight size={18} aria-hidden="true"/>
      </> : <><ToothFairy/> {title}</>}
    </button>
    <dialog ref={dialog} className="photo-chat" aria-label={reading ? 'PDF reader' : title} onClose={() => { setTip(undefined); setReading(undefined); setShowEvidence(false); setConfirmClear(false); trigger.current?.focus(); }}
      onScrollCapture={() => setTip(undefined)} onPointerDown={e => { if (!(e.target as Element).closest('.chat-cite')) setTip(undefined); }}
      onCancel={e => { if (reading) { e.preventDefault(); closeReader(); } else if (tip) { e.preventDefault(); setTip(undefined); } }}>
      {tip && rect && <div className="chat-tooltip" role="tooltip" style={rect.top > 165 ? { bottom: window.innerHeight - rect.top + 5 } : { top: Math.min(rect.bottom + 5, window.innerHeight - 165) }}>
        <strong>{tip.title}</strong> · {tip.year}
      </div>}
      {reading && <Suspense fallback={<button className="btn secondary" onClick={closeReader}>Back · Opening PDF…</button>}>
        <Reader id={reading} close={closeReader}/>
      </Suspense>}
      <div className="photo-chat-layout" hidden={!!reading}>
        <header className="sheet-head"><ToothFairy/><h2>{title}</h2>
          {(turns.length > 0 || storageError) && <button type="button" className="icon-button chat-trash" aria-label="Clear chat"
            disabled={!!pending} onClick={() => setConfirmClear(!confirmClear)}><Trash2 size={17}/></button>}
          <button type="button" className="icon-button" autoFocus aria-label={'Close ' + subject + ' assistant'} onClick={() => dialog.current?.close()}><X size={20}/></button>
        </header>
        {confirmClear && <div className="chat-disclosure">Delete this conversation? Your scan will stay.
          <button type="button" onClick={clearChat}>Delete</button><button type="button" onClick={() => setConfirmClear(false)}>Cancel</button></div>}
        {storageError && <p role="alert" className="alert">{storageError}</p>}
        <div className="ev-tabs" role="group" aria-label="Assistant view">
          <button aria-pressed={!showEvidence} onClick={() => setShowEvidence(false)}>Chat</button>
          <button aria-pressed={showEvidence} onClick={() => setShowEvidence(true)}>Evidence</button>
        </div>
        {showEvidence && <EvidencePanel turns={turns} selected={selected ?? turns.length-1} pick={setSelected} open={read}/>}
        <div className="ev-conversation" hidden={showEvidence}>
        <div className="chat-source">{source}</div>
        {bridge && <small className="chat-disclosure">{photo && !memory
          ? failedUpload ? 'Retrying sends the photo and results to the online AI service again.'
            : 'Sending your first question shares this photo and scan results with the online AI service.'
          : 'Follow-up questions share this chat and scan details with the online AI service.'}</small>}
        {error && <p role="alert" className="alert">{error}</p>}
        <div className="chat-transcript" ref={transcript} role="log" aria-label={subject === 'photo' ? 'Photo conversation' : 'Finding conversation'}>
          {turns.map((turn, i) => <div className="chat-turn" key={i}>
            <p className="chat-question"><span className="sr-only">You: </span>{turn.question}</p>
            <div className="fairy-reply"><ToothFairy/>
              <Answer turn={turn} photo={photo} detections={detections} show={setTip} read={read}/>
            </div>
            {turn.trace && <button className="ev-jump" onClick={() => { setSelected(i); setShowEvidence(true); }}>
              View evidence · {turn.trace.hits.length} retrieved
            </button>}
          </div>)}
          {pending && <div className="chat-turn"><p className="chat-question">{pending}</p>
            <div className="fairy-reply"><ToothFairy/><p className="chat-answer" role="status">Preparing a reply…</p></div>
          </div>}
        </div>
        <div className="chips chat-prompts" aria-label="Suggested questions">{prompts.map(prompt =>
          <button type="button" disabled={!!pending} key={prompt} onClick={() => ask(prompt)}>{prompt}</button>)}</div>
        <form className="chat-compose" onSubmit={event => { event.preventDefault(); ask(question); }}>
          <label className="sr-only" htmlFor={questionId}>Your question about the {subject}</label>
          <input id={questionId} disabled={!!pending} value={question} onChange={event => setQuestion(event.target.value)}
            placeholder="Ask about this result" maxLength={500}/>
          <button type="submit" className="btn primary" aria-label={'Send ' + subject + ' question'} disabled={!!pending || !question.trim()}><Send size={18}/></button>
        </form>
        {onAskDentist && <button className="handoff" type="button" onClick={() => {
          const draft = question.trim() || turns.at(-1)?.question || '';
          dialog.current?.close();
          onAskDentist(draft);
        }}>Take a question to a dentist</button>}
        </div>
      </div>
    </dialog>
  </>;
}
