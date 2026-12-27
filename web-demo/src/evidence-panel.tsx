import { useState } from 'react';
import { BookOpen, ChevronDown, FileText } from 'lucide-react';
import { rankDocuments, type Turn } from './chat-evidence';
import { library, sources, vocabulary, type Topic } from './dental-library';

const labels: Record<Topic, string> = { caries: 'Caries', calculus: 'Calculus', gingiva: 'Gums', crowding: 'Crowding', spacing: 'Spacing' };
const directory = Object.keys(sources) as (keyof typeof sources)[];
type Open = (id: string) => void;

function Library({ open }: { open: Open }) {
  const [filter, setFilter] = useState<Topic>();
  const cards = library.filter(c => !filter || c.topics.includes(filter));
  const keys = directory.filter(k => cards.some(c => c.source === k));
  return <section className="ev-library">
    <h3>Offline library</h3>
    <div className="ev-filters">
      {[undefined, ...Object.keys(vocabulary) as Topic[]].map(t => <button key={t ?? 'all'}
        aria-pressed={t === filter} onClick={() => setFilter(t)}>{t ? labels[t] : 'All'}</button>)}
    </div>
    <small>{keys.length} sources · {cards.length} passages · Bilingual PDF summaries</small>
    {keys.map(k => <button key={k} className="ev-file" onClick={() => open(cards.find(c => c.source === k)!.id)}>
      <FileText size={17}/><span>{sources[k].title}</span><small>{sources[k].year}</small>
    </button>)}
  </section>;
}

export function EvidencePanel({ turns, selected, pick, open }: {
  turns: Turn[]; selected: number; pick: (index: number) => void; open: Open;
}) {
  const turn = turns[selected];
  const trace = turn?.trace;
  const docs = turn ? rankDocuments(turn) : [];
  return <div className="ev-panel">
    {turn && <label className="ev-select">Question
      <select value={selected} onChange={event => pick(Number(event.target.value))}>
        {turns.map((t, i) => <option value={i} key={i}>{i+1}. {t.question}</option>).reverse()}
      </select>
    </label>}
    {!turn ? <p>Ask a question to see its retrieval scores, or explore the library below.</p> :
      !trace ? <p>This conversation predates retrieval logs. Ask again to record a ranking.</p> :
      <>
        <div className="ev-overview">
          <small>ON-DEVICE RETRIEVAL <span>{trace.elapsedMs < .1 ? '<0.1' : trace.elapsedMs.toFixed(1)} ms</span></small>
          <div>{[[trace.scanned,'Scanned'],[trace.eligible,'Eligible'],[trace.hits.length,'Retrieved'],[docs.length,'Sources']].map(([n,l]) =>
            <span key={l}><strong>{n}</strong>{l}</span>)}</div>
        </div>
        {docs.length ? <>
          <h3>Source ranking <small>{docs.filter(d => d.number).length} cited</small></h3>
          <details className="ev-help"><summary>How the scores work</summary>
            Topic match adds 1 point. Each word in a matched keyword phrase adds 3 points, including overlapping phrases.
            The highest passage score sets the document score. Bars are relative to the top result. Emergency cues get 100 priority points.
            These points measure retrieval relevance only. The timer covers the local search.
          </details>
          {docs.map(({doc, number, score, rows}, i) => <article className="ev-card" key={doc.url}>
            <div className="ev-line"><span>#{i+1} · {doc.year}</span>
              {number ? <b>Cited [{number}]</b> : <small>Retrieved</small>}
              <strong>{score} {score === 1 ? 'pt' : 'pts'}</strong>
            </div>
            <button className="ev-title" onClick={() => open(rows.find(r => r.cited)?.id ?? rows[0].id)}>
              <span>{doc.title}</span><BookOpen size={17}/>
            </button>
            <progress value={score} max={docs[0].score} aria-label={'Relative score for ' + doc.title}/>
            <details><summary>{rows.length} {rows.length === 1 ? 'passage' : 'passages'} · {rows[0].terms.join(', ') || 'Topic match'} <ChevronDown size={13}/></summary>
              {rows.map(row => <button key={row.id} className="ev-passage" onClick={() => open(row.id)}>
                <strong>{row.score} {row.score === 1 ? 'pt' : 'pts'} {row.cited && '· Cited'} · {row.terms.join(', ') || 'Topic match'}</strong>
                {library.find(c => c.id === row.id)?.en}
              </button>)}
            </details>
          </article>)}
        </> : <p>No matching passage was retrieved for this question.</p>}
      </>}
    <Library open={open}/>
  </div>;
}
