import { useId, useRef, useState, type ReactNode } from 'react';
import { Send, Sparkles, X } from 'lucide-react';
type Props = {
  title: string;
  subject: 'photo' | 'finding';
  source: ReactNode;
  prompts: string[];
  answerQuestion: (question: string) => string;
  triggerDetail?: string;
  onAskDentist?: (question: string) => void;
};

export function ChatSheet({ title, subject, source, prompts, answerQuestion, triggerDetail, onAskDentist }: Props) {
  const titleId = useId();
  const questionId = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const transcript = useRef<HTMLDivElement>(null);
  const [question, setQuestion] = useState('');
  const [turns, setTurns] = useState<{ question: string; answer: string }[]>([]);
  function ask(text: string) {
    const query = text.trim();
    if (!query) return;
    const answer = answerQuestion(query);
    setTurns(previous => [...previous, { question: query, answer }]);
    setQuestion('');
    requestAnimationFrame(() => {
      if (transcript.current) transcript.current.scrollTop = transcript.current.scrollHeight;
    });
  }

  return <>
    <button ref={trigger} type="button" className={triggerDetail ? 'help-option ai-option' : 'btn secondary ask-photo'} onClick={() => dialog.current?.showModal()}>
      {triggerDetail ? <><span className="help-symbol"><Sparkles size={21}/></span><span><strong>Ask AI</strong><small>{triggerDetail}</small></span></> : <><Sparkles size={18}/> {title}</>}
    </button>
    <dialog ref={dialog} className="photo-chat" aria-labelledby={titleId} onClose={() => trigger.current?.focus()}>
      <div className="photo-chat-layout">
        <header className="sheet-head"><h2 id={titleId}>{title}</h2>
          <button type="button" className="icon-button" autoFocus aria-label={'Close ' + subject + ' assistant'} onClick={() => dialog.current?.close()}><X size={20}/></button>
        </header>
        <div className="chat-source">{source}</div>
        <div className="chat-transcript" ref={transcript} role="log" aria-label={subject === 'photo' ? 'Photo conversation' : 'Finding conversation'}>
          {turns.map((turn, i) => <div className="chat-turn" key={i}>
            <p className="chat-question"><span className="sr-only">You: </span>{turn.question}</p>
            <p className="chat-answer"><span className="sr-only">Assistant: </span>{turn.answer}</p>
          </div>)}
        </div>
        <div className="chips chat-prompts" aria-label="Suggested questions">{prompts.map(prompt =>
          <button type="button" key={prompt} onClick={() => ask(prompt)}>{prompt}</button>)}</div>
        <form className="chat-compose" onSubmit={event => { event.preventDefault(); ask(question); }}>
          <label className="sr-only" htmlFor={questionId}>Your question about the {subject}</label>
          <input id={questionId} value={question} onChange={event => setQuestion(event.target.value)}
            placeholder="Ask about this result" maxLength={500}/>
          <button type="submit" className="btn primary" aria-label={'Send ' + subject + ' question'} disabled={!question.trim()}><Send size={18}/></button>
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
