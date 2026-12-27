import { useEffect, useRef, useState } from 'react';
import { ArrowLeft, ChevronLeft, ChevronRight, ExternalLink, Minus, Plus } from 'lucide-react';
import { getDocument, GlobalWorkerOptions, type RenderTask } from 'pdfjs-dist/legacy/build/pdf.mjs';
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url';
import { library, sources } from './dental-library';

GlobalWorkerOptions.workerSrc = workerUrl;
const editions: Partial<Record<keyof typeof sources, [string, string]>> = {
  middle: ['Original PDF', 'https://www.aapd.org/globalassets/media/publications/archives/huang-17-03.pdf'],
  probe: ['Parallel edition · PDF', 'https://www.efp.org/fileadmin/uploads/efp/Documents/Campaigns/New_Classification/Reports/Consensus_report__Workgroup_1__Chapple_et_al-2018-Journal_of_Clinical_Periodontology.pdf'],
  delphi: ['2020 edition · PDF', 'https://pure.rug.nl/ws/files/157198432/When_to_intervene_in_the_caries_proces.pdf'],
  crowded: ['Full text', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8786262/'],
  polish: ['Full text', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6516960/'],
};
export default function EvidenceReader({ id, close }: { id: string; close: () => void }) {
  const card = library.find(c => c.id === id)!;
  const doc = sources[card.source];
  const edition = editions[card.source];
  const pages = library.filter(c => c.source === card.source);
  const [index, page] = useState(pages.indexOf(card));
  const [zoom, scale] = useState(1);
  const [state, status] = useState<'loading'|'ready'|'error'>('loading');
  const canvas = useRef<HTMLCanvasElement>(null);
  const viewport = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let disposed = false;
    let task: RenderTask | undefined;
    const job = getDocument({ url: import.meta.env.BASE_URL + 'readings/' + card.source + '.pdf', isEvalSupported: false });
    status('loading');
    async function render() {
      const doc = await job.promise;
      const sheet = await doc.getPage(index + 1);
      if (disposed || !canvas.current) return;
      const target = canvas.current;
      const view = sheet.getViewport({ scale: 3 });
      target.width = view.width;
      target.height = view.height;
      task = sheet.render({ canvas: target, viewport: view });
      await task.promise;
      if (!disposed) {
        status('ready');
        viewport.current?.scrollTo(0, 0);
      }
    }
    render().catch(() => { if (!disposed) status('error'); });
    return () => { disposed = true; task?.cancel(); void job.destroy(); };
  }, [card.source, index]);
  return <section className="ev-reader" aria-label="PDF reader">
    <header><button className="icon-button" autoFocus onClick={close} aria-label="Back to evidence"><ArrowLeft size={19}/></button>
      <strong>PDF summary</strong><small>Offline · {doc.year}</small></header>
    <div className="ev-toolbar">
      <button aria-label="Previous page" disabled={!index} onClick={() => page(index-1)}><ChevronLeft size={18}/></button>
      <span>{index+1} / {pages.length}</span>
      <button aria-label="Next page" disabled={index === pages.length-1} onClick={() => page(index+1)}><ChevronRight size={18}/></button>
      <button aria-label="Zoom out" disabled={zoom <= 1} onClick={() => scale(zoom-.25)}><Minus size={16}/></button>
      <span>{Math.round(zoom*100)}%</span>
      <button aria-label="Zoom in" disabled={zoom >= 2.5} onClick={() => scale(zoom+.25)}><Plus size={16}/></button>
    </div>
    <div className="ev-paper" ref={viewport}>
      {state === 'loading' && <p role="status">Loading offline PDF…</p>}
      {state === 'error' && <div role="alert">PDF unavailable. Saved text follows.
        <h3>{doc.title}</h3><p>{pages[index].en}</p><p>{pages[index].vi}</p></div>}
      <canvas key={index} ref={canvas} hidden={state !== 'ready'} style={{width: zoom*100+'%'}}
        aria-label={doc.title + '. ' + pages[index].en + ' ' + pages[index].vi}/>
    </div>
    <footer>
      <a href={doc.url} target={window.DentalChat ? '_self' : '_blank'} rel="noreferrer">Source <ExternalLink size={14}/></a>
      {edition && <a href={edition[1]} target={window.DentalChat ? '_self' : '_blank'} rel="noreferrer">{edition[0]} <ExternalLink size={14}/></a>}
    </footer>
  </section>;
}
