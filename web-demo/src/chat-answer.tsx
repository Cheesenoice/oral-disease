import { useEffect, useRef } from 'react';
import { reference, type Detection, type Turn } from './chat-evidence';

export type Tooltip = { title: string; year: number; anchor: HTMLElement };
export function Answer({ turn, photo, detections, show, read }: {
  turn: Turn; photo?: string; detections: Detection[]; show: (tip?: Tooltip) => void;
  read: (id: string) => void;
}) {
  const refs: string[] = [];
  const hover = useRef<number | undefined>(undefined);
  const stopHover = () => window.clearTimeout(hover.current);
  useEffect(() => stopHover, []);
  const boxes = detections.filter(d => turn.areas.includes(d.area));
  return <div className="chat-answer">
    <span className="sr-only">Assistant: </span>
    {turn.parts.map((part, i) => {
      const doc = reference(part);
      if (!doc) return <span key={i}>{i ? ' ' : ''}{part.text}</span>;
      if (!refs.includes(doc.url)) refs.push(doc.url);
      const number = refs.indexOf(doc.url) + 1;
      const open = (anchor: HTMLElement) => show({ title: doc.title, year: doc.year, anchor });
      return <span key={i}> <button type="button" className="chat-cite"
        aria-label={part.text + ' [' + number + '] ' + doc.title + ', ' + doc.year}
        onClick={() => { stopHover(); read(part.card!); }} onFocus={e => open(e.currentTarget)}
        onPointerEnter={e => {
          if (e.pointerType !== 'mouse') return;
          open(e.currentTarget);
          stopHover();
          const anchor = e.currentTarget;
          hover.current = window.setTimeout(() => {
            if (anchor.getClientRects().length) read(part.card!);
          }, 1100);
        }}
        onPointerLeave={e => { stopHover(); if (e.pointerType === 'mouse') show(); }}
        onBlur={() => show()}>{part.text}<sup>[{number}]</sup></button></span>;
    })}
    {photo && boxes.length > 0 && <figure className="chat-map">
      <img alt="Detector locations on the displayed photo" src={photo}/>
      {boxes.map(({area, normalizedXYWH: [x,y,w,h]}) =>
        <span key={area} style={{ left: x*100+'%', top: y*100+'%', width: w*100+'%', height: h*100+'%' }}>
          <b>{area}</b>
        </span>)}
    </figure>}
  </div>;
}
