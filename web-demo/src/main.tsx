import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Activity, ArrowLeft, Building2, CalendarDays, ClipboardList, Home, Menu, Stethoscope, X } from 'lucide-react';
import '@fontsource/be-vietnam-pro/400.css';
import '@fontsource/be-vietnam-pro/500.css';
import '@fontsource/be-vietnam-pro/600.css';
import '@fontsource/be-vietnam-pro/700.css';
import '@fontsource/be-vietnam-pro/800.css';
import '@fontsource/playfair-display/400.css';
import { initialState, update, type Action, type State } from './model';
import { migrate } from './migration';
import { Patient } from './patient';
import { Staff } from './staff';
import { clearFlag } from './threshold-review';
import { Brand, Primary, ToothFairy } from './ui';
import './styles.css';

export type Role = 'patient' | 'dentist' | 'reception' | 'manager';
export type Go = (screen: string) => void;
export type Perform = (action: Action) => boolean;
export type LocalScan = { id: string; group: string; createdAt: number; image: string; boxes: { model: string; label: string; score: number; x: number; y: number; w: number; h: number }[] };
export type LocalCase = { id: string; scanId: string; createdAt: number; question: string; reply: string; repliedAt?: number };

declare global {
  interface Window {
    DentalSelfieNative?: {
      analyzeImage(dataUrl: string, group: string, callback: string): void;
      listLocalScans(): string;
      deleteLocalScan(id: string): boolean;
      reviewScan?(id: string, model: string, token: string): void;
    };
    onScanReview?: (token: string, result: { boxes?: LocalScan['boxes']; threshold?: number; error?: boolean }) => void;
  }
}

const key = 'dentalselfie.web.demo.v1';
const localCaseKey = 'dentalselfie.local.cases.v1';
const roles = [
  { id: 'patient', label: 'Patient', icon: Home },
  { id: 'dentist', label: 'Dentist', icon: Stethoscope },
  { id: 'reception', label: 'Reception', icon: CalendarDays },
  { id: 'manager', label: 'Manager', icon: Activity },
] as const;
const tabs = [
  { id: 'home', label: 'Home', icon: Home },
  { id: 'cases', label: 'My cases', icon: ClipboardList },
  { id: 'appointments', label: 'Appointments', icon: CalendarDays },
  { id: 'clinic', label: 'Clinic', icon: Building2 },
];

function route() {
  const [role, screen] = location.hash.slice(1).split('/');
  return {
    role: roles.find(item => item.id === role)?.id ?? 'patient',
    screen: screen || (role && role !== 'patient' ? 'inbox' : 'home'),
  };
}

function load(): State {
  try {
    const saved = localStorage.getItem(key);
    if (saved) {
      const state = migrate(JSON.parse(saved) as State);
      return { ...state, cases: state.cases.filter(entry => entry.id !== 'DS-1001' && entry.id !== 'DS-1002') };
    }
  } catch { /* Use the built-in examples when browser storage is unavailable. */ }
  return initialState();
}

function App() {
  const [state, setState] = useState(load);
  const [resetVersion, setResetVersion] = useState(0);
  const [{ role, screen }, setRoute] = useState(route);
  const [menu, setMenu] = useState(false);
  const [notice, setNotice] = useState('');
  const [reset, setReset] = useState(false);
  const [localCases, setLocalCases] = useState<LocalCase[]>(() => {
    try { return JSON.parse(localStorage.getItem(localCaseKey) || '[]') as LocalCase[]; } catch { return []; }
  });
  const [localScans, setLocalScans] = useState<LocalScan[]>(() => {
    try { return window.DentalSelfieNative ? JSON.parse(window.DentalSelfieNative.listLocalScans()) as LocalScan[] : []; }
    catch { return []; }
  });

  useEffect(() => {
    const change = () => { setRoute(route()); setNotice(''); window.scrollTo(0, 0); };
    window.addEventListener('hashchange', change);
    return () => window.removeEventListener('hashchange', change);
  }, []);
  useEffect(() => {
    const refresh = () => { try { setLocalScans(window.DentalSelfieNative ? JSON.parse(window.DentalSelfieNative.listLocalScans()) as LocalScan[] : []); } catch { /* Keep last known local records. */ } };
    window.addEventListener('dental-scan-updated', refresh);
    return () => window.removeEventListener('dental-scan-updated', refresh);
  }, []);
  useEffect(() => {
    try { localStorage.setItem(key, JSON.stringify(state)); } catch { /* Current session remains usable. */ }
  }, [state]);
  useEffect(() => {
    try { localStorage.setItem(localCaseKey, JSON.stringify(localCases)); } catch { /* Keep current in-memory cases. */ }
  }, [localCases]);
  useEffect(() => {
    if (!menu) return;
    function close(event: KeyboardEvent) { if (event.key === 'Escape') setMenu(false); }
    document.addEventListener('keydown', close);
    return () => document.removeEventListener('keydown', close);
  }, [menu]);

  const go: Go = next => { location.hash = role + '/' + next; };
  const perform: Perform = action => {
    try { setState(update(state, action)); setNotice(''); return true; }
    catch (error) { setNotice(error instanceof Error ? error.message : 'Try again.'); return false; }
  };
  const submitLocalCase = (scanId: string, question: string) => {
    const id = 'LC-' + crypto.randomUUID();
    setLocalCases(current => [{ id, scanId, question, createdAt: Date.now(), reply: '' }, ...current]);
    return id;
  };
  const replyLocalCase = (id: string, reply: string) => {
    setLocalCases(current => current.map(item => item.id === id ? { ...item, reply, repliedAt: Date.now() } : item));
  };
  const patient = role === 'patient';
  const main = patient ? tabs.some(tab => tab.id === screen) : screen === 'inbox';
  const staffTabs = roles.filter(item => item.id !== 'patient');
  const patientTab = screen.startsWith('case-') || screen.startsWith('history') || screen.startsWith('local-') || screen.startsWith('share-local-') ? 'cases'
    : screen === 'book' ? 'appointments' : screen === 'assistant' ? 'clinic' : main ? screen : 'home';

  return <div className="app">
    <a className="skip" href="#content" onClick={event => { event.preventDefault(); document.getElementById('content')?.focus(); }}>Skip to content</a>
    <header className="app-bar">
      {!main && <button className="icon-button back" type="button" aria-label="Back"
        onClick={() => go(patient ? (screen.startsWith('case-') || screen.startsWith('local-case-') || screen.startsWith('local-scan-') ? 'cases' : screen.startsWith('share-local-') ? 'result' : screen === 'history' ? 'cases' : screen === 'result' ? 'scan' : screen === 'consent' ? 'result' : screen === 'book' ? 'appointments' : 'home') : 'inbox')}><ArrowLeft size={21}/></button>}
      <Brand/>
      <div className="app-tools"><span className="demo-label">On this device</span><button type="button" className="icon-button menu-button"
        aria-label="Switch role" aria-expanded={menu} onClick={() => { setReset(false); setMenu(true); }}><Menu size={21}/></button></div>
    </header>
    <main id="content" tabIndex={-1} className={'content' + (patient && screen === 'scan' ? ' scan-content' : '')}>
      {notice && <div className="alert" role="alert">{notice}</div>}
      {patient ? <Patient key={resetVersion} screen={screen} state={state} go={go} perform={perform} localScans={localScans} localCases={localCases} submitLocalCase={submitLocalCase} />
        : <Staff key={role + screen} role={role} screen={screen} state={state} go={go} perform={perform} localScans={localScans} localCases={localCases} replyLocalCase={replyLocalCase}/>}
    </main>
    <nav className="bottom-nav" aria-label={patient ? 'Patient navigation' : 'Clinic navigation'}>
      {patient ? tabs.map(({ id, label, icon: Icon }) => <a href={'#patient/' + id} key={id} aria-current={patientTab === id ? 'page' : undefined}>
        <span><Icon size={20}/></span>{label}</a>) : <>
        {staffTabs.map(({ id, label, icon: Icon }) => <a href={'#' + id + '/inbox'} key={id} aria-current={role === id && !screen.startsWith('calendar') ? 'page' : undefined}>
          <span><Icon size={20}/></span>{label}</a>)}
        <a href={'#' + role + '/calendar'} aria-current={screen.startsWith('calendar') ? 'page' : undefined}>
          <span><CalendarDays size={20}/></span>Calendar</a>
      </>}
    </nav>
    {menu && <div className="scrim" onClick={() => setMenu(false)}>
      <section className="sheet" role="dialog" aria-modal="true" aria-labelledby="role-title" onClick={event => event.stopPropagation()}>
        <div className="sheet-head"><div><span className="sheet-grip" aria-hidden="true"/><h2 id="role-title">Switch role</h2></div>
          <button type="button" autoFocus className="icon-button" onClick={() => setMenu(false)} aria-label="Close"><X size={20}/></button></div>
        <div className="role-list">{roles.map(({ id, label, icon: Icon }) => <a key={id} href={'#' + id + '/' + (id === 'patient' ? 'home' : 'inbox')}
          className={'role-choice ' + (role === id ? 'selected' : '')} onClick={() => setMenu(false)}><Icon size={20}/>{label}{role === id && <span>Current role</span>}</a>)}</div>
        {window.DentalChat && <button className="role-choice" type="button" onClick={() => { setMenu(false); window.DentalChat?.settings(); }}><ToothFairy/> AI chat settings</button>}
        {reset ? <div className="callout"><p>Clear the patient cases, appointments and saved examples on this device? Manage your API key separately in AI chat settings.</p><Primary onClick={() => {
          try { sessionStorage.removeItem('dentalselfie.current-photo'); } catch { /* In-memory reset still works. */ }
          setState(initialState()); setResetVersion(version => version + 1); location.hash = 'patient/home'; setMenu(false);
          localScans.forEach(scan => clearFlag(scan.id));
          setLocalCases([]);
        }}>Clear local data</Primary></div>
          : <button type="button" className="text-link" onClick={() => setReset(true)}>Clear local data</button>}
      </section>
    </div>}
  </div>;
}

createRoot(document.getElementById('root')!).render(<App/>);
