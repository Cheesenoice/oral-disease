import { useId, useRef, useState, type ReactNode } from 'react';
import { Send, Sparkles, X } from 'lucide-react';
declare global {
  interface Window {
    DentalChat?: { settings(): void; configured(): boolean; ask(id: string, text: string, jpeg: string): boolean };
    onDentalChat?: (id: string, answer: string) => void;
  }
}
type Memory = { imageAnalysis: string; modelAnalysis: string; conversation: string; requestedLanguage: string };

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
  detections?: unknown;
  subject: 'photo' | 'finding';
  source: ReactNode;
  prompts: string[];
  answerQuestion: (question: string) => string;
  triggerDetail?: string;
  onAskDentist?: (question: string) => void;
};

export function ChatSheet({ title, subject, source, prompts, answerQuestion, triggerDetail, onAskDentist, context, photo, detections }: Props) {
  const titleId = useId();
  const questionId = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const transcript = useRef<HTMLDivElement>(null);
  const [question, setQuestion] = useState('');
  const [turns, setTurns] = useState<{ question: string; answer: string }[]>([]);
  const [memory, setMemory] = useState<Memory>();
  const [error, setError] = useState('');
  const [failedUpload, setFailedUpload] = useState(false);
  const [pending, setPending] = useState('');
  const bridge = window.DentalChat;
  async function ask(text: string) {
    const query = text.trim();
    if (!query || pending) return;
    const scroll = () => requestAnimationFrame(() => {
      if (transcript.current) transcript.current.scrollTop = transcript.current.scrollHeight;
    });
    function finish(answer: string) {
      setPending('');
      setTurns(previous => [...previous, { question: query, answer }]);
      scroll();
    }
    if (!bridge) {
      setQuestion('');
      finish('Offline guide · ' + answerQuestion(query));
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
        const result = JSON.parse(answer);
        const next = result.context;
        if (![result.answer, next.imageAnalysis, next.modelAnalysis, next.conversation]
          .every(v => typeof v === 'string' && v.trim())) throw new Error();
        setMemory({ imageAnalysis: memory?.imageAnalysis ?? next.imageAnalysis,
          modelAnalysis: memory?.modelAnalysis ?? next.modelAnalysis, conversation: next.conversation,
          requestedLanguage: typeof next.requestedLanguage === 'string' ? next.requestedLanguage : memory?.requestedLanguage ?? '' });
        setFailedUpload(false);
        finish(result.answer);
      } catch {
        setFailedUpload(upload);
        fail(answer.startsWith('{') ? 'Incomplete analysis. Please retry.' : answer);
      }
    };
    const payload = JSON.stringify({ focus: context, detectorResults: detections, context: memory ?? null,
      history: turns.slice(-10), question: query });
    const timer = setTimeout(() => receive(id, 'Request timed out. Please retry.'), 55000);
    if (!bridge.ask(id, payload, jpeg)) {
      clearTimeout(timer);
      fail('Chat is busy or the request is too large. Try again shortly.');
      return;
    }
    window.onDentalChat = receive;
    scroll();
  }

  return <>
    <button ref={trigger} type="button" className={triggerDetail ? 'help-option ai-option' : 'btn secondary ask-photo'} onClick={() => dialog.current?.showModal()}>
      {triggerDetail ? <><span className="help-symbol"><Sparkles size={21}/></span><span><strong>Ask AI</strong><small>{triggerDetail}</small></span></> : <><Sparkles size={18}/> {title}</>}
    </button>
    <dialog ref={dialog} className="photo-chat" aria-labelledby={titleId} onClose={() => { trigger.current?.focus(); }}>
      <div className="photo-chat-layout">
        <header className="sheet-head"><h2 id={titleId}>{title}</h2>
          <button type="button" className="icon-button" autoFocus aria-label={'Close ' + subject + ' assistant'} onClick={() => dialog.current?.close()}><X size={20}/></button>
        </header>
        <div className="chat-source">{source}</div>
        {bridge && <small className="chat-disclosure">{photo && !memory
          ? failedUpload ? 'Retrying sends the photo and results to the online AI service again.'
            : 'Sending your first question shares this photo and scan results with the online AI service.'
          : 'Follow-up questions share this chat and scan details with the online AI service.'}</small>}
        {error && <p role="alert" className="alert">{error}</p>}
        <div className="chat-transcript" ref={transcript} role="log" aria-label={subject === 'photo' ? 'Photo conversation' : 'Finding conversation'}>
          {turns.map((turn, i) => <div className="chat-turn" key={i}>
            <p className="chat-question"><span className="sr-only">You: </span>{turn.question}</p>
            <p className="chat-answer"><span className="sr-only">Assistant: </span>{turn.answer}</p>
          </div>)}
          {pending && <div className="chat-turn"><p className="chat-question">{pending}</p><p className="chat-answer" role="status">Preparing a reply…</p></div>}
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
    </dialog>
  </>;
}
