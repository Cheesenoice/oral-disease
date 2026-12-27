import { useState, type ReactNode } from 'react';
import { findingsFor, patientAreas, type Area } from './findings';
import { ArrowDownRight, ArrowUpRight, ChevronRight } from 'lucide-react';
import { scenarios, type Scenario } from './model';

export const media = (name: string) => import.meta.env.BASE_URL + 'media/' + name + '.webp';

export function ToothFairy({ wave = false }: { wave?: boolean }) {
  return <img className={wave ? 'fairy-wave' : 'fairy-avatar'} alt="" draggable={false}
    src={import.meta.env.BASE_URL + (wave ? 'tooth-fairy-wave.png' : 'dentalselfie.png')}/>;
}

export function Brand() {
  return <div className="brand"><img className="brand-icon" src={import.meta.env.BASE_URL + 'dentalselfie.png'} alt="" />
    <span>Dental<span className="brand-accent">Selfie</span><small>Dental clinic</small></span></div>;
}

export function Intro({ title, children }: { title: string; children?: ReactNode }) {
  return <header className="intro"><h1>{title}</h1>{children && <p>{children}</p>}</header>;
}

export function Section({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return <section className="section"><div className="section-head"><h2>{title}</h2>{action}</div>{children}</section>;
}

export function Row({ icon, title, subtitle, onClick }: { icon?: ReactNode; title: ReactNode; subtitle?: ReactNode; onClick: () => void }) {
  return <button type="button" className="row" onClick={onClick}>
    {icon && <span className="row-icon">{icon}</span>}
    <span className="row-text"><strong>{title}</strong>{subtitle && <small>{subtitle}</small>}</span><ChevronRight size={18} className="muted" />
  </button>;
}

export function Primary({ children, onClick, disabled }: { children: ReactNode; onClick?: () => void; disabled?: boolean }) {
  return <button type={onClick ? 'button' : 'submit'} className="btn primary" disabled={disabled} onClick={onClick}>{children}</button>;
}

export function Secondary({ children, onClick, disabled }: { children: ReactNode; onClick: () => void; disabled?: boolean }) {
  return <button type="button" className="btn secondary" disabled={disabled} onClick={onClick}>{children}</button>;
}

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="empty"><ArrowDownRight size={22}/><strong>{title}</strong>{children && <p>{children}</p>}</div>;
}

export function Photo({ scenario, selected, onSelect, original = false, guide = false, areas, attribution, extra = false, compactTools, toggleOriginal }: {
  scenario: Scenario; selected?: string; onSelect?: (id: string) => void;
  original?: boolean; guide?: boolean; areas?: Area[];
  attribution?: { area: Area; opacity: number }; extra?: boolean;
  compactTools?: boolean; toggleOriginal?: () => void;
}) {
  const [zoom, setZoom] = useState(false);
  const [rotated, setRotated] = useState(false);
  const visible = areas ?? patientAreas(findingsFor(scenario));
  const region = (box: Area['box']) => ({
    left: box[0] * 100 + '%', top: box[1] * 100 + '%',
    width: box[2] * 100 + '%', height: box[3] * 100 + '%',
  });
  return <div className="photo-viewer">
    <figure className={'photo ' + (guide ? 'with-guide' : '')}>
      <div className="photo-plane" style={{ transform: 'rotate(' + (rotated ? 90 : 0) + 'deg) scale(' +
        ((rotated ? 2 / 3 : 1) * (zoom ? 1.4 : 1)) + ')' }}>
        <img src={media('mouth')} alt={extra ? 'Supplemental sample crop of the front teeth' : 'Sample photo of teeth'}
          className={extra ? 'supplement' : 'example-' + scenario} />
        {!original && !extra && visible.map(area => <button type="button" key={area.id} aria-label={'Select Area ' + area.number + ' on photo'}
          aria-pressed={selected === area.id} className={'finding-box ' + (selected === area.id ? 'chosen' : '')}
          style={region(area.box)} onClick={() => onSelect?.(area.id)}><span>{area.number}</span></button>)}
        {!original && !extra && attribution && <span aria-hidden="true" className="attribution-map"
          style={{ ...region(attribution.area.box), opacity: attribution.opacity }}/>}
      </div>
      {guide && <span className="photo-guide" aria-hidden="true"/>}
    </figure>
    {compactTools && <details className="compact-tools"><summary>Photo tools</summary><div className="viewer-tools">
      {visible.length > 0 && <button type="button" onClick={toggleOriginal}>{original ? 'Show boxes' : 'Show original'}</button>}
      <button type="button" onClick={() => setZoom(!zoom)}>{zoom ? 'Reset zoom' : 'Zoom in'}</button>
      <button type="button" onClick={() => setRotated(!rotated)}>{rotated ? 'Reset rotation' : 'Rotate photo'}</button>
    </div></details>}
    {!guide && onSelect && !compactTools && <div className="viewer-tools">
      <button type="button" onClick={() => setZoom(!zoom)}>{zoom ? 'Reset zoom' : 'Zoom in'}</button>
      <button type="button" onClick={() => setRotated(!rotated)}>{rotated ? 'Reset rotation' : 'Rotate photo'}</button>
    </div>}
  </div>;
}

export function TextLink({ children, onClick }: { children: ReactNode; onClick: () => void }) {
  return <button type="button" className="text-link" onClick={onClick}>{children}<ArrowUpRight size={15}/></button>;
}
