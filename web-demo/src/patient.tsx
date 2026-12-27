import { useEffect, useRef, useState, type ReactNode } from 'react';
import { photoRegionExplanations } from './photo-assistant';
import { ArrowRight, Bookmark, CalendarDays, Camera, Check, ClipboardList, Clock3, Cross, Image, LockKeyhole, MapPin, MessageCircle, ScanLine, Stethoscope, SwitchCamera, Trash2 } from 'lucide-react';
import { eventLabels, serviceInfo, scenarios, services, slots, statusOf, type Case, type Scenario, type State } from './model';
import { Empty, Intro, media, Photo, Primary, Row, Secondary, Section, TextLink, ToothFairy } from './ui';
import { findingsFor, patientAreas, retakeGuides, type Area, type Finding } from './findings';
import { PhotoChat, ScanChat } from './photo-chat';
import { clearFlag } from './threshold-review';
import type { Go, LocalCase, LocalScan, Perform } from './main';

const caseRoute = (id: string) => 'case-' + id;
const sampleId = () => 'DS-' + Array.from(crypto.getRandomValues(new Uint8Array(4)), byte => byte.toString(16).padStart(2, '0')).join('').toUpperCase();
const slotText = (id: string) => {
  const slot = slots.find(item => item.id === id);
  return slot ? slot.day + ' · ' + slot.time : '';
};
const contactOptions = ['Afternoons', 'After 18:00', 'Weekends'];

type Capture = { scenario: Scenario; point?: string; shareArea?: string; attempt: string };
type NativeScan = { ok: boolean; id?: string; error?: string; message?: string; boxes?: { model: string; label: string; score: number; x: number; y: number; w: number; h: number }[] };
declare global { interface Window { __dentalResult?: (id: number, json: string) => void } }
function restoreCapture(): Capture {
  try {
    const saved = JSON.parse(sessionStorage.getItem('dentalselfie.current-photo') ?? 'null');
    if (saved && Object.hasOwn(scenarios, saved.scenario) && typeof saved.attempt === 'string') return saved;
  } catch { /* Restricted storage still supports an in-memory photo check. */ }
  return { scenario: 'health', attempt: '' };
}

export function Patient({ state, screen, go, perform, localScans, localCases, submitLocalCase }: { state: State; screen: string; go: Go; perform: Perform; localScans: LocalScan[]; localCases: LocalCase[]; submitLocalCase: (scanId: string, question: string) => string }) {
  const [goal, setGoal] = useState<'health' | 'alignment'>('health');
  const [capture] = useState(restoreCapture);
  const [scenario, setScenario] = useState<Scenario>(capture.scenario);
  const [point, setPoint] = useState<string | undefined>(capture.point);
  const [draftQuestion, setDraftQuestion] = useState('');
  const [shareArea, setShareArea] = useState<string | undefined>(capture.shareArea);
  const [original, setOriginal] = useState(false);
  const [attempt, setAttempt] = useState(capture.attempt);
  const [bookingService, setBookingService] = useState(services[0].id);
  const [showSaved, setShowSaved] = useState(false);
  const [nativeScan, setNativeScan] = useState<{ dataUrl: string; result: NativeScan }>();
  const [scanBusy, setScanBusy] = useState(false);
  const [cameraOn, setCameraOn] = useState(false);
  const [facingMode, setFacingMode] = useState<'environment' | 'user'>('environment');
  const [cameraError, setCameraError] = useState('');
  const [frozenFrameUrl, setFrozenFrameUrl] = useState('');
  const [switchFrameUrl, setSwitchFrameUrl] = useState('');
  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | undefined>(undefined);
  const cameraRequestRef = useRef(0);
  const galleryInputRef = useRef<HTMLInputElement>(null);
  const entries = state.cases.filter(entry => entry.patient);
  const current = entries.find(entry => entry.id === screen.slice(5));
  const currentLocalScan = screen.startsWith('local-scan-') ? localScans.find(item => item.id === screen.slice('local-scan-'.length)) : undefined;
  const currentLocalCase = screen.startsWith('local-case-') ? localCases.find(item => item.id === screen.slice('local-case-'.length)) : undefined;
  const sharedScan = currentLocalCase ? localScans.find(item => item.id === currentLocalCase.scanId) : undefined;
  const details = scenarios[scenario];
  useEffect(() => {
    try {
      sessionStorage.setItem('dentalselfie.current-photo', JSON.stringify({ scenario, attempt, point, shareArea }));
    } catch { /* Keep the current result in memory. */ }
  }, [scenario, attempt, point, shareArea]);
  useEffect(() => {
    if (cameraOn && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
      void videoRef.current.play().catch(() => setCameraError('Camera preview could not start. Tap the shutter to retry.'));
    }
  }, [cameraOn]);
  useEffect(() => {
    if (screen === 'scan') return;
    cameraRequestRef.current++;
    streamRef.current?.getTracks().forEach(track => track.stop());
    streamRef.current = undefined;
    setCameraOn(false);
  }, [screen]);

  function analyze(sample: Scenario) {
    setNativeScan(undefined);
    setScenario(sample);
    setPoint(undefined);
    setShareArea(undefined);
    setOriginal(false);
    setAttempt(sampleId());
    go('result');
  }

  function analyzeRealPhoto(file?: File) {
    if (!file) return;
    if (!window.DentalSelfieNative) { analyze(goal); return; }
    setPoint(undefined);
    setShareArea(undefined);
    setScanBusy(true);
    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = String(reader.result);
      const id = Date.now() % 1_000_000_000;
      window.__dentalResult = (callbackId, json) => {
        if (callbackId !== id) return;
        const result = JSON.parse(json) as NativeScan;
        setNativeScan({ dataUrl, result }); setScanBusy(false); setAttempt(sampleId());
        if (result.ok) { window.dispatchEvent(new Event('dental-scan-updated')); go('result'); }
      };
      window.DentalSelfieNative?.analyzeImage(dataUrl, goal, String(id));
    };
    reader.onerror = () => setScanBusy(false);
    reader.readAsDataURL(file);
  }

  function previewFrame(video: HTMLVideoElement, mirrored: boolean) {
    if (!video.videoWidth || !video.videoHeight) return '';
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext('2d');
    if (!context) return '';
    if (mirrored) { context.translate(canvas.width, 0); context.scale(-1, 1); }
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL('image/jpeg', 0.92);
  }

  async function openCamera(mode: 'environment' | 'user' = facingMode, switching = false) {
    setCameraError('');
    setFrozenFrameUrl('');
    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError('This device does not expose a camera to the app. Choose a photo from the gallery instead.');
      return;
    }
    const requestId = ++cameraRequestRef.current;
    const previousStream = streamRef.current;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: {
        facingMode: { exact: mode }, width: { ideal: 1920 }, height: { ideal: 1080 },
      } });
      if (requestId !== cameraRequestRef.current) { stream.getTracks().forEach(track => track.stop()); return; }
      const video = videoRef.current;
      if (video) {
        video.srcObject = stream;
        await video.play();
        if (switching && 'requestVideoFrameCallback' in video) {
          await new Promise<void>(resolve => {
            let done = false;
            const finish = () => { if (!done) { done = true; resolve(); } };
            video.requestVideoFrameCallback(finish);
            window.setTimeout(finish, 500);
          });
        }
      }
      if (requestId !== cameraRequestRef.current) { stream.getTracks().forEach(track => track.stop()); return; }
      streamRef.current = stream;
      setFacingMode(mode);
      setCameraOn(true);
      setSwitchFrameUrl('');
      previousStream?.getTracks().forEach(track => track.stop());
    } catch (error) {
      if (requestId !== cameraRequestRef.current) return;
      if (!previousStream) {
        streamRef.current = undefined;
        if (videoRef.current) videoRef.current.srcObject = null;
      } else if (videoRef.current) {
        videoRef.current.srcObject = previousStream;
        void videoRef.current.play().catch(() => undefined);
      }
      setCameraOn(Boolean(previousStream));
      setSwitchFrameUrl('');
      setCameraError(error instanceof Error ? error.message : 'Camera permission or camera device is unavailable.');
    }
  }

  function startScan() {
    if (screen !== 'scan') go('scan');
    if (!cameraOn) void openCamera();
  }

  function switchCamera() {
    const next = facingMode === 'environment' ? 'user' : 'environment';
    if (cameraOn) {
      const video = videoRef.current;
      setSwitchFrameUrl(video ? previewFrame(video, facingMode === 'user') : '');
      void openCamera(next, true);
    } else void openCamera(next);
  }

  function captureCameraFrame() {
    const video = videoRef.current;
    if (!video || !video.videoWidth || !video.videoHeight) {
      setCameraError('Camera preview is not ready yet.');
      return;
    }
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const context = canvas.getContext('2d');
    if (!context) { setCameraError('Could not prepare this frame. Try again.'); return; }
    const mirrored = facingMode === 'user';
    if (mirrored) { context.translate(canvas.width, 0); context.scale(-1, 1); }
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    setFrozenFrameUrl(canvas.toDataURL('image/jpeg', 0.92));
    streamRef.current?.getTracks().forEach(track => track.stop());
    streamRef.current = undefined;
    setCameraOn(false);
    canvas.toBlob(blob => {
      if (!blob) { setCameraError('Could not capture this frame. Try again.'); return; }
      analyzeRealPhoto(new File([blob], `dental-photo-${Date.now()}.jpg`, { type: 'image/jpeg' }));
    }, 'image/jpeg', 0.92);
  }

  function askDentist(text: string) {
    if (nativeScan?.result.ok && nativeScan.result.id) {
      setDraftQuestion(text);
      setShareArea(point);
      go('share-local-' + nativeScan.result.id);
      return;
    }
    const explicit = text.match(/\b(?:area|box|region)\s*#?\s*(\d+)\b/i);
    const area = explicit ? findingsFor(scenario).find(item => item.number === Number(explicit[1]))?.id : point;
    setDraftQuestion(text);
    setShareArea(area);
    go('consent');
  }

  function startQuestion() {
    setDraftQuestion('');
    go('question');
  }

  if (screen.startsWith('case-') && current) return <CaseDetail key={current.id} entry={current} perform={perform}/>;
  if (screen.startsWith('local-case-') && currentLocalCase) return <LocalCaseDetail entry={currentLocalCase} scan={sharedScan} go={go}/>;
  if (screen.startsWith('share-local-')) {
    const scan = localScans.find(item => item.id === screen.slice('share-local-'.length));
    if (scan) return <LocalShareForm scan={scan} go={go} initialQuestion={draftQuestion} selectedArea={shareArea} onSubmit={question => {
      const id = submitLocalCase(scan.id, question);
      go('local-case-' + id);
    }}/>;
  }
  if (currentLocalScan) return <LocalScanDetail scan={currentLocalScan} go={go} canShare={!localCases.some(item => item.scanId === currentLocalScan.id)} onShare={() => go('share-local-' + currentLocalScan.id)} onDelete={() => {
    if (window.DentalSelfieNative?.deleteLocalScan(currentLocalScan.id)) {
      clearFlag(currentLocalScan.id);
      window.dispatchEvent(new Event('dental-scan-updated'));
      go('cases');
    }
  }} canDelete={!localCases.some(item => item.scanId === currentLocalScan.id)}/>;
  if (screen === 'home') {
    const latest = entries.find(entry => entry.stage === 'photo' || entry.appointment?.status === 'offered') ?? entries[0];
    return <>
      <Intro title="Your dental care"/>
      {latest && <section className="returning"><Row icon={<ClipboardList size={20}/>} title={statusOf(latest)}
        subtitle="Open your latest case" onClick={() => go(caseRoute(latest.id))}/></section>}
      <section className="hero" aria-label="Photo check">
        <img src={media('clinic')} alt="Dentist in an illustrative clinic"/>
        <div className="hero-content"><h2>Check your teeth</h2>
          <p>Explore a photo with AI or send it to a dentist.</p>
          <button type="button" className="hero-button" onClick={startScan}><Camera size={17}/> Start photo check</button></div>
      </section>
      <Section title="Contact the clinic"><div className="list patient-contact">
        <Row icon={<Stethoscope size={21}/>} title="Ask a dentist" subtitle="Send a question. Find the reply in My cases." onClick={startQuestion}/>
        <Row icon={<CalendarDays size={21}/>} title="Book a visit" subtitle="Request an appointment at the clinic." onClick={() => go('book')}/>
        <Row icon={<ToothFairy wave/>} title="Clinic guide" subtitle="Opening hours, fees and visit preparation." onClick={() => go('assistant')}/>
      </div></Section>
    </>;
  }
  if (screen === 'scan') return <div className="scan-screen">
    <div className="segments scan-modes" aria-label="Photo check purpose">{(['health', 'alignment'] as const).map(item =>
      <button type="button" key={item} aria-pressed={goal === item} onClick={() => { setGoal(item); setNativeScan(undefined); }}>{scenarios[item].title}</button>)}</div>
    <div className={'camera-viewfinder ' + (cameraOn ? 'camera-live' : 'camera-idle')}>
      {!cameraOn && frozenFrameUrl && <img className="camera-frozen" src={frozenFrameUrl} alt="Captured dental photo"/>}
      {cameraOn && <video ref={videoRef} autoPlay playsInline muted
        aria-label={facingMode === 'environment' ? 'Rear camera preview' : 'Front camera preview'}
        className={facingMode === 'user' ? 'camera-video mirrored' : 'camera-video'}/>}
      {switchFrameUrl && <img className="camera-switch-cover" src={switchFrameUrl} alt="" aria-hidden="true"/>}
      <div className="camera-corners" aria-hidden="true"><i/><i/><i/><i/></div>
      {cameraError && <div className="camera-error" role="alert">{cameraError}</div>}
      {scanBusy && <div className="camera-busy" role="status" aria-label="Analyzing photo on this device"/>}
    </div>
    <div className="camera-control-box" role="group" aria-label="Camera controls">
      <button className="camera-action" type="button" title="Choose from gallery" aria-label="Choose a dental photo from gallery"
        disabled={scanBusy} onClick={() => galleryInputRef.current?.click()}><Image size={21}/></button>
      <button className="camera-shutter" type="button" disabled={scanBusy}
        aria-label={cameraOn ? 'Capture photo' : 'Open camera'}
        onClick={() => cameraOn ? captureCameraFrame() : void openCamera()}><span/></button>
      <button className="camera-action" type="button" title="Switch camera" aria-label={facingMode === 'environment' ? 'Switch to front camera' : 'Switch to rear camera'}
        disabled={scanBusy} onClick={switchCamera}><SwitchCamera size={21}/></button>
    </div>
    <input ref={galleryInputRef} className="camera-file-input" aria-label="Choose a dental photo from gallery" type="file" accept="image/*" disabled={scanBusy}
      onChange={event => { analyzeRealPhoto(event.currentTarget.files?.[0]); event.currentTarget.value = ''; }}/>
  </div>;
  if (screen === 'result') {
    const findings: Finding[] = nativeScan?.result.ok ? (nativeScan.result.boxes ?? []).map((box, index) => ({
      id: 'native-' + index, number: index + 1, box: [box.x, box.y, box.w, box.h],
      label: box.label, detector: box.model, score: box.score,
    })) : findingsFor(scenario);
    const areas = patientAreas(findings);
    const area = findings.find(item => item.id === point);
    function selectArea(id?: string) {
      setPoint(id);
      setOriginal(false);
    }
    return <div className="patient-result">
      <Intro title={nativeScan?.result.ok ? 'On-device analysis complete' : 'Your photo check'}>{nativeScan?.result.ok
        ? `${nativeScan.result.boxes?.length ?? 0} areas marked · Analyzed on this device.`
        : areas.length ? areas.length + ' areas marked. Tap a box to ask about that spot.' : details.title}</Intro>
      {nativeScan?.result.ok ? <div className="photo-viewer"><NativeDetectionPhoto dataUrl={nativeScan.dataUrl} findings={findings}
        selected={area?.id} onSelect={selectArea}/><p>{nativeScan.result.message} · {findings.length} findings</p></div>
        : <Photo scenario={scenario} selected={point} original={original} onSelect={selectArea} compactTools
        toggleOriginal={() => setOriginal(!original)}/>}
      {areas.length > 0 && <section className="area-target" aria-labelledby="photo-focus-title">
        <h2 id="photo-focus-title">Ask about</h2>
        <div className="chips area-chip-scroll" role="group" aria-labelledby="photo-focus-title" tabIndex={0}>
          <button type="button" aria-pressed={!area} onClick={() => selectArea()}>Whole photo</button>
          {areas.map(item => {
            const finding = findings.find(candidate => candidate.id === item.id);
            const score = Math.round(((finding as Finding | undefined)?.score ?? 0) * 100);
            const model = finding?.detector.toLowerCase();
            return <button type="button" key={item.id} aria-pressed={item.id === area?.id}
              aria-label={nativeScan?.result.ok ? `Area ${item.number}: ${finding?.label ?? 'marked region'}, ${score}% model score` : `Select Area ${item.number}`}
              data-model={nativeScan?.result.ok ? model : undefined}
              onClick={() => selectArea(item.id)}>{nativeScan?.result.ok ? <>{finding?.label ?? `Area ${item.number}`} · {score}%</> : `Area ${item.number}`}</button>;
          })}
        </div>
        <div className="area-explainer" aria-live="polite">
          <strong>{area?.label ?? 'Whole photo summary'}</strong>
          <p>{nativeScan?.result.ok
            ? area ? `The ${area.detector} model marked this region with a ${Math.round(((area as Finding).score ?? 0) * 100)}% detector score. This score is not a calibrated probability.`
              : `The on-device models marked ${new Intl.ListFormat('en').format(findings.map(item => item.label.toLowerCase()))}. Tap an area to inspect it.`
            : area ? 'The sample marks ' + photoRegionExplanations[area.detector] + '.'
              : 'The sample marks ' + new Intl.ListFormat('en').format(findings.map(item => item.label.toLowerCase())) + '. Tap an area to see where.'}</p>
        </div>
      </section>}
      {!nativeScan?.result.ok && details.problem && <div className="callout"><p>{details.problem}</p>
        <Primary onClick={startScan}>{scenario === 'failed' ? 'Try again' : 'Retake photo'}</Primary></div>}
      <Section title={nativeScan?.result.ok ? 'Next step' : 'Who would you like to ask?'}><div className="help-options">
        {nativeScan?.result.ok ? <ScanChat scanId={nativeScan.result.id} photo={nativeScan.dataUrl} key={attempt} boxes={findings} selected={area ? findings.indexOf(area) : undefined} onAskDentist={askDentist}/>
          : <PhotoChat key={attempt + point} scenario={scenario} selected={point} onAskDentist={askDentist}/>}
        <button type="button" className="help-option dentist-option" onClick={() => askDentist('')}>
          <span className="help-symbol"><Stethoscope size={21}/></span><span><strong>{nativeScan?.result.ok ? 'Share with dentist' : 'Ask a dentist'}</strong><small>{nativeScan?.result.ok ? 'Choose to share this photo and ask a question.' : `Share ${area ? 'Area ' + area.number : 'your photo'} for a personal reply`}</small></span>
        </button>
      </div></Section>
      <div className="result-utilities">
        <button type="button" className="result-tile" onClick={() => {
          if (nativeScan?.result.ok) { setShowSaved(true); go('cases'); }
          else { perform({ type: 'save', scenario }); setShowSaved(true); go('cases'); }
        }}>
          <span className="help-symbol"><Bookmark size={22}/></span><strong>{nativeScan?.result.ok ? 'View photo history' : 'Save photo'}</strong>
        </button>
        <button type="button" className="result-tile booking-tile" onClick={() => go('book')}>
          <span className="help-symbol"><CalendarDays size={22}/></span><strong>Book a visit</strong>
        </button>
      </div>
    </div>;
  }
  if (screen === 'consent' || screen === 'question') {
    const hasPhoto = screen === 'consent';
    return <Consent key={screen} scenario={hasPhoto ? scenario : undefined} areaId={hasPhoto ? shareArea : undefined}
      initialQuestion={draftQuestion} go={go} onSubmit={(concern, contact) => {
        const id = (hasPhoto && attempt) || sampleId();
        let sent: boolean;
        if (!hasPhoto) sent = perform({ type: 'askDentist', id, concern, contact });
        else if (entries.some(entry => entry.id === id)) sent = perform({ type: 'message', id, text: concern, areaId: shareArea });
        else sent = perform({ type: 'submit', id, scenario, consent: true, concern, contact, areaId: shareArea });
        if (sent) go(caseRoute(id));
      }}/>;
  }
  if (screen === 'cases') return <>
    <Intro title="My cases">Find dentist replies and saved photo checks.</Intro>
    <div className="segments"><button type="button" aria-pressed={!showSaved} onClick={() => setShowSaved(false)}>Shared with clinic</button>
      <button type="button" aria-pressed={showSaved} onClick={() => setShowSaved(true)}>Photo history</button></div>
    {showSaved ? <>
      {localScans.length > 0 && <Section title="Photos analyzed on this device"><div className="list">{localScans.map(scan => <Row key={scan.id}
        icon={<Image size={18}/>} title={scan.group === 'disease' ? 'Dental health check' : 'Smile alignment check'}
        subtitle={<>{new Date(scan.createdAt).toLocaleString()} · {scan.boxes.length} areas marked{localCases.some(item => item.scanId === scan.id) ? ' · Shared with dentist' : ''}</>}
        onClick={() => go('local-scan-' + scan.id)}/>)}</div></Section>}
      {state.saved.length > 0 && <Section title="Saved examples"><div className="list">{state.saved.map((item, index) => <div className="saved" key={index}>
        <Row icon={<Image size={18}/>} title={scenarios[item].title} subtitle="Saved sample photo" onClick={() => analyze(item)}/>
        <button type="button" className="icon-button" aria-label="Delete saved photo" onClick={() => perform({ type: 'unsave', index })}><Trash2 size={18}/></button></div>)}</div></Section>}
      {localScans.length === 0 && state.saved.length === 0 && <Empty title="No photo history yet">Photos analyzed on this phone will appear here and stay on this device.</Empty>}
      </> :
      <>
        {localCases.length > 0 && <Section title="On this device"><div className="list">{localCases.map(item => <Row key={item.id}
          icon={<Stethoscope size={18}/>} title={item.reply ? 'Dentist replied' : 'Waiting for dentist'}
          subtitle={<>{item.id} · {new Date(item.createdAt).toLocaleString()}</>}
          onClick={() => go('local-case-' + item.id)}/>)}</div></Section>}
        {entries.length ? <CaseList entries={entries} go={go}/> : localCases.length === 0 ? <Empty title="No shared cases">Share a photo with the dentist to start a local review.</Empty> : null}
      </>}
    <div className="actions"><Primary onClick={startScan}><ScanLine size={19}/> Check a photo</Primary></div>
  </>;
  if (screen === 'appointments') {
    const appointments = entries.filter(entry => entry.stage === 'booking' || entry.appointment);
    return <><Intro title="Appointments">Confirm or change your appointment and see how to prepare.</Intro>
      {appointments.length ? <CaseList entries={appointments} go={go}/> : <Empty title="No appointments yet">Choose a service and the clinic will suggest a time.</Empty>}
      <div className="actions"><Primary onClick={() => go('book')}><CalendarDays size={19}/> Book a visit</Primary></div></>;
  }
  if (screen === 'book') return <><Intro title="Book a visit">Choose a service and reception will suggest a time.</Intro>
    <form className="form" onSubmit={event => {
      event.preventDefault();
      const contact = String(new FormData(event.currentTarget).get('contact'));
      const id = sampleId();
      if (perform({ type: 'direct', id, contact, service: bookingService })) go(caseRoute(id));
    }}>
      <label>Service<select value={bookingService} onChange={event => setBookingService(event.target.value)}>{services.map(service => <option key={service.id} value={service.id}>{service.title}</option>)}</select></label>
      <label>Preferred time<select name="contact">{contactOptions.map(option => <option key={option}>{option}</option>)}</select></label>
      <Primary>Request an appointment <ArrowRight size={18}/></Primary>
    </form></>;
  if (screen === 'assistant') return <ClinicGuide go={go} askDentist={startQuestion}/>;
  if (screen === 'clinic') return <>
    <Intro title="DentalSelfie clinic">Sample clinic information.</Intro>
    <img className="clinic-photo" src={media('clinic')} alt="Illustrative dentist and clinic"/>
    <div className="list clinic-info"><div><MapPin size={19}/> District 3, Ho Chi Minh City</div><div><Clock3 size={19}/> Monday to Saturday, 08:00 to 19:00</div><div><Stethoscope size={19}/> Dr. Thanh An · Dental examinations and consultations</div></div>
    <Section title="Clinic services"><div className="list">{services.map(service =>
      <Row key={service.title} icon={<Cross size={18}/>} title={service.title} subtitle={service.duration + ' · From ' + service.fee}
        onClick={() => { setBookingService(service.id); go('book'); }}/>)}</div></Section>
    <div className="actions"><Secondary onClick={() => go('assistant')}><ToothFairy/> Clinic guide</Secondary></div>
  </>;
  return <Empty title="This screen is unavailable"><TextLink onClick={() => go('home')}>Return home</TextLink></Empty>;
}

function Consent({ scenario, areaId, initialQuestion, go, onSubmit }: { scenario?: Scenario; areaId?: string; initialQuestion: string; go: Go; onSubmit: (concern: string, contact: string) => void }) {
  const [allowed, setAllowed] = useState(false);
  const [text, setText] = useState(initialQuestion);
  const [simulateError, setSimulateError] = useState(false);
  const [failed, setFailed] = useState(false);
  const area = findingsFor(scenario).find(item => item.id === areaId);
  return <><Intro title="Ask a dentist">Your dentist will review your question. Look for their reply in My cases.</Intro>
    <div className="recipient"><span className="help-symbol"><Stethoscope size={21}/></span><div><small>To</small><strong>DentalSelfie clinical team</strong></div></div>
    {scenario && <details className="attached-photo"><summary><Image size={16}/> Attached photo · {area ? 'Area ' + area.number : 'Whole photo'}</summary>
      <Photo scenario={scenario} selected={areaId} original={!areaId} areas={patientAreas(findingsFor(scenario)).filter(item => item.id === areaId)}/></details>}
    <form className="form" onSubmit={event => {
      event.preventDefault();
      if (simulateError && !failed) { setFailed(true); return; }
      const fields = new FormData(event.currentTarget);
      onSubmit(text.trim(), String(fields.get('contact')));
    }}>
      <div className="field"><label htmlFor="dentist-question">Your question</label><textarea id="dentist-question" name="concern" rows={3} required maxLength={500} value={text} onChange={event => setText(event.target.value)} placeholder="What would you like your dentist to review?"/></div>
      <label>Preferred contact time<select name="contact">{contactOptions.map(option => <option key={option}>{option}</option>)}</select></label>
      <label className="check"><input type="checkbox" checked={allowed} onChange={event => setAllowed(event.target.checked)}/><span>{scenario ? 'Share this photo and my question with the dentist.' : 'Share my question with the dentist.'}</span></label>
      <details><summary>Demo options</summary><label className="check"><input type="checkbox" checked={simulateError} onChange={event => {setSimulateError(event.target.checked);setFailed(false);}}/> Simulate a send interruption</label></details>
      {failed && <div className="alert" role="alert">Sending was interrupted. Your question is still here.</div>}
      <Primary disabled={!allowed || !text.trim()}><LockKeyhole size={18}/> {failed ? 'Retry sending' : 'Send to dentist'}</Primary>
      <TextLink onClick={() => go(scenario ? 'result' : 'home')}>Cancel</TextLink>
    </form></>;
}

function CaseList({ entries, go }: { entries: Case[]; go: Go }) {
  return <div className="list">{entries.map(entry => <Row key={entry.id} icon={<ClipboardList size={19}/>}
    title={statusOf(entry)} subtitle={<>{entry.id} · {entry.appointment ? slotText(entry.appointment.slot) : (serviceInfo(entry.service)?.title ?? entry.service)}</>}
    onClick={() => go(caseRoute(entry.id))}/>)}</div>;
}

function CaseDetail({ entry, perform }: { entry: Case; perform: Perform }) {
  const [question, setQuestion] = useState(false);
  const [point, setPoint] = useState(entry.replyArea ?? entry.areaId);
  const [extra, setExtra] = useState(false);
  const areas = patientAreas(findingsFor(entry.scenario, entry.publishedObservation), entry.published, entry.removed);
  const [original, setOriginal] = useState(false);
  const appointment = entry.appointment;
  return <><Intro title={statusOf(entry)}>{entry.id} · {serviceInfo(entry.service)?.title ?? entry.service}</Intro>
    {entry.stage === 'new' && <div className="callout" role="status"><Clock3 size={19}/><div><strong>With the clinical team</strong><p>Look for the dentist’s reply here in My cases.</p></div></div>}
    {entry.reply && <Section title="Dentist’s reply"><div className="callout"><Stethoscope size={20}/><div><strong>Dr. Thanh An</strong>{entry.replyArea && entry.replyArea === point && <small> · Selected area</small>}<p>{entry.reply}</p></div></div></Section>}
    {entry.scenario && <><Photo scenario={entry.scenario} areas={areas} selected={point} onSelect={setPoint} original={original} extra={extra}/>
      <div className="photo-actions"><button className="text-link" type="button" onClick={() => setOriginal(!original)}>{original ? 'Show boxes' : 'Show original'}</button><span>{entry.views} sample photo(s)</span></div>
      {entry.views > 1 && <div className="segments"><button type="button" aria-pressed={!extra} onClick={() => setExtra(false)}>Original view</button><button type="button" aria-pressed={extra} onClick={() => setExtra(true)}>Supplemental crop</button></div>}
      {!extra && <AreaList areas={areas} selected={point} select={id => { setPoint(id); setOriginal(false); }}>
        {point && areas.some(area => area.id === point) && <Secondary onClick={() => setQuestion(true)}>Message dentist about this area</Secondary>}
      </AreaList>}</>}
    <div className="callout"><strong>Your question</strong><p>{entry.concern}</p></div>
    {entry.stage === 'photo' && <div className="actions"><div className="callout"><strong>Capture guide</strong><p>{retakeGuides[entry.retake ?? 'front']}</p></div><Primary onClick={() => perform({ type: 'addPhoto', id: entry.id })}><Camera size={18}/> Add sample photo</Primary></div>}
    {entry.stage === 'reviewed' && (!appointment || appointment.status === 'cancelled') &&
      <Section title="Suggested visit"><div className="callout"><strong>{serviceInfo(entry.service)?.title ?? entry.service}</strong><p>Dr. Thanh An · {serviceInfo(entry.service)?.duration ?? '30 min'}</p>
        <p>Sample consultation fee from {serviceInfo(entry.service)?.fee ?? 'VND 200,000'}.</p></div>
        <div className="actions"><Primary onClick={() => perform({ type: 'request', id: entry.id })}>Request an appointment</Primary></div></Section>}
    {appointment && <Section title="Your appointment">
      <div className="callout"><CalendarDays size={21}/><div><strong>{slotText(appointment.slot)}</strong><p>DentalSelfie · District 3, Ho Chi Minh City</p>
      {appointment.status === 'confirmed' && <p>Bring any previous dental records you have.</p>}</div></div>
      {appointment.status === 'confirmed' && <details><summary>How should I prepare?</summary>
        <p>Arrive for your {serviceInfo(entry.service)?.title.toLowerCase() ?? 'visit'} at {slotText(appointment.slot)}. Bring any previous dental records and write down questions you want to discuss.</p>
        <p className="attachment">Sources · Your appointment · Sample clinic visit guide</p>
      </details>}
      {appointment.status === 'offered' && <div className="actions"><Primary onClick={() => perform({ type: 'confirm', id: entry.id })}><Check size={18}/> Confirm appointment</Primary></div>}
      {(['offered', 'confirmed', 'missed'] as const).some(status => status === appointment.status) &&
        <div className="actions"><Secondary onClick={() => perform({ type: 'reschedule', id: entry.id })}>Request a new time</Secondary>
        {appointment.status !== 'missed' && <TextLink onClick={() => perform({ type: 'cancel', id: entry.id })}>Cancel appointment</TextLink>}</div>}
    </Section>}
    {entry.proposal && <Section title="Treatment proposal"><div className="callout"><strong>Sample estimate {entry.proposal.fee}</strong><p>{entry.proposal.text}</p>
        {entry.proposal.decision && <p>{({ accepted: 'You accepted this proposal.', deferred: 'You are considering this proposal.', declined: 'You declined this proposal.' })[entry.proposal.decision]}</p>}</div>
      {!entry.proposal.decision || entry.proposal.decision === 'deferred' ? <div className="actions">
        <Primary onClick={() => perform({ type: 'decision', id: entry.id, decision: 'accepted' })}>Accept proposal</Primary>
        {!entry.proposal.decision && <Secondary onClick={() => perform({ type: 'decision', id: entry.id, decision: 'deferred' })}>Decide later</Secondary>}
        <TextLink onClick={() => perform({ type: 'decision', id: entry.id, decision: 'declined' })}>Decline proposal</TextLink>
      </div> : null}</Section>}
    {appointment?.status === 'attended' && <Section title="After your visit"><div className="callout"><p>{entry.proposal?.care || 'Review your dentist’s instructions from the visit. Send any follow-up questions here.'}</p></div>
      <div className="actions"><Secondary onClick={() => perform({ type: 'recall', id: entry.id })}>Request a follow-up visit</Secondary></div></Section>}
    <Section title="Messages with the clinic">
      {entry.areaQuestions?.map((item, index) => <p className="attachment" key={index}>Area {findingsFor(entry.scenario, true).find(area => area.id === item.areaId)?.number} · {item.text}</p>)}
      {entry.messages.length > 0 && <ul className="messages">{entry.messages.map((text, i) => <li key={i}>{text}</li>)}</ul>}
      {question ? <form className="form" onSubmit={event => {
        event.preventDefault();
        const field = event.currentTarget;
        const text = String(new FormData(field).get('message')).trim();
        if (text && perform({ type: 'message', id: entry.id, text, areaId: point })) { field.reset(); setQuestion(false); }
      }}><label>Question<textarea autoFocus name="message" placeholder="What would you like to ask your dentist?" required maxLength={500}/></label><Primary>Send question</Primary></form>
        : <Secondary onClick={() => setQuestion(true)}><MessageCircle size={18}/> Message your dentist</Secondary>}
    </Section>
    <Section title="History"><ol className="timeline">{entry.events.slice().reverse().map((item, i) => <li key={i}><strong>{eventLabels[item.kind]}</strong>
      <small>{new Date(item.at).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Ho_Chi_Minh' })}</small></li>)}</ol></Section>
  </>;
}

function ClinicGuide({ go, askDentist }: { go: Go; askDentist: () => void }) {
  return <><div className="fairy-guide">
    <Intro title="Clinic guide">Plan your visit to DentalSelfie.</Intro>
    <ToothFairy wave/>
  </div>
    <div className="guide-faq">{[
      ['When is the clinic open?', 'Monday to Saturday, 08:00 to 19:00 in Ho Chi Minh City.'],
      ['How much does a visit cost?', services.map(item => item.title + ' from ' + item.fee).join('. ') + '.'],
      ['What should I bring?', 'Bring any previous dental records and a list of questions for the dentist.'],
    ].map(([title, answer]) => <details key={title}><summary>{title}</summary><p>{answer}</p></details>)}</div>
    <Section title="Need personal advice?"><div className="list">
      <Row icon={<Stethoscope size={20}/>} title="Ask a dentist" subtitle="Send a private question to the clinical team." onClick={askDentist}/>
      <Row icon={<CalendarDays size={20}/>} title="Book a visit" onClick={() => go('book')}/>
    </div></Section>
  </>;
}

function NativeDetectionPhoto({ dataUrl, findings, selected, onSelect }: { dataUrl: string; findings: Finding[]; selected?: string; onSelect: (id?: string) => void }) {
  return <figure className="photo local-detection-photo">
    <img src={dataUrl} alt="Photo analyzed on this device"/>
    {findings.map(item => <button type="button" key={item.id} data-model={item.detector.toLowerCase()} className={'finding-box ' + (item.id === selected ? 'chosen' : '')}
      aria-label={`Select Area ${item.number}: ${item.label}, ${Math.round((item.score ?? 0) * 100)}% detector score`}
      aria-pressed={item.id === selected}
      style={{ left: item.box[0] * 100 + '%', top: item.box[1] * 100 + '%', width: item.box[2] * 100 + '%', height: item.box[3] * 100 + '%' }}
      onClick={() => onSelect(item.id)}><span aria-hidden="true">{item.number}</span></button>)}
  </figure>;
}

function LocalShareForm({ scan, go, onSubmit, initialQuestion, selectedArea }: { scan: LocalScan; go: Go; onSubmit: (question: string) => void; initialQuestion: string; selectedArea?: string }) {
  const [question, setQuestion] = useState(initialQuestion);
  const [consented, setConsented] = useState(false);
  return <>
    <Intro title="Share with your dentist">Review the photo and choose whether the dentist role on this device can see it.</Intro>
    <LocalPhotoWithBoxes scan={scan} alt="Photo you are considering sharing" selectedArea={selectedArea}/>
    <form className="form" onSubmit={event => { event.preventDefault(); if (consented && question.trim()) onSubmit(question.trim()); }}>
      <label htmlFor="local-dentist-question">What would you like the dentist to review?</label>
      <textarea id="local-dentist-question" rows={3} maxLength={500} required value={question} onChange={event => setQuestion(event.target.value)} placeholder="Describe your concern or ask about a marked area."/>
      <label className="check"><input type="checkbox" checked={consented} onChange={event => setConsented(event.target.checked)}/>
        <span>I agree to make this photo and question visible in the dentist role on this device. Nothing is sent over the internet.</span></label>
      <Primary disabled={!consented || !question.trim()}><LockKeyhole size={18}/> Send for local dentist review</Primary>
      <TextLink onClick={() => go('result')}>Cancel</TextLink>
    </form>
  </>;
}

function LocalCaseDetail({ entry, scan, go }: { entry: LocalCase; scan?: LocalScan; go: Go }) {
  return <>
    <Intro title={entry.reply ? 'Dentist replied' : 'Waiting for dentist'}>{entry.id} · Stored on this device</Intro>
    {scan && <LocalPhotoWithBoxes scan={scan} alt="Shared dental photo"/>}
    <Section title="Your question"><p className="callout">{entry.question}</p></Section>
    {entry.reply ? <Section title="Dentist's reply"><p className="callout">{entry.reply}</p><small>{entry.repliedAt ? new Date(entry.repliedAt).toLocaleString() : ''}</small></Section>
      : <div className="callout">No reply yet. Switch to the Dentist role on this device to review the photo.</div>}
    <div className="actions"><Secondary onClick={() => go('cases')}>Back to My cases</Secondary></div>
  </>;
}

function LocalScanDetail({ scan, go, onDelete, onShare, canDelete, canShare }: { scan: LocalScan; go: Go; onDelete: () => void; onShare: () => void; canDelete: boolean; canShare: boolean }) {
  return <>
    <Intro title={scan.group === 'disease' ? 'Dental health photo' : 'Smile alignment photo'}>
      Saved on this device · {new Date(scan.createdAt).toLocaleString()}
    </Intro>
    <LocalPhotoWithBoxes scan={scan} alt="Your dental photo analyzed on this device"/>
    <ScanChat key={scan.id} scanId={scan.id} photo={scan.image} boxes={scan.boxes}/>
    <Section title="Model suggestions">
      {scan.boxes.length ? <ul>{scan.boxes.map((box, index) => <li key={index}>{box.label} · {Math.round(box.score*100)}% model score</li>)}</ul>
        : <p>No regions were marked in this photo.</p>}
      <small>These visual suggestions are not a diagnosis. This device stores the scan. Online AI chat is optional.</small>
    </Section>
    <div className="actions"><Secondary onClick={() => go('cases')}>Back to photo history</Secondary>
      {canShare && <Primary onClick={onShare}><Stethoscope size={18}/> Share with dentist</Primary>}
      {canDelete ? <TextLink onClick={onDelete}><Trash2 size={17}/> Delete photo from this device</TextLink>
        : <p>This photo is attached to a dentist review. Keep it until the review is complete.</p>}</div>
  </>;
}

function LocalPhotoWithBoxes({ scan, alt, selectedArea }: { scan: LocalScan; alt: string; selectedArea?: string }) {
  return <figure className="photo local-detection-photo">
    <img src={scan.image} alt={alt}/>
    {scan.boxes.map((box, index) => <span key={index} data-model={box.model.toLowerCase()} className={'finding-box ' + (selectedArea === 'native-' + index ? 'chosen' : '')}
      aria-label={`${box.label}, ${Math.round(box.score * 100)}%`}
      style={{ left: `${box.x * 100}%`, top: `${box.y * 100}%`, width: `${box.w * 100}%`, height: `${box.h * 100}%` }}>
      <span aria-hidden="true">{index + 1}</span>
    </span>)}
  </figure>;
}

function AreaList({ areas, selected, select, children }: {
  areas: Area[]; selected?: string; select: (id: string) => void; children?: ReactNode;
}) {
  if (!areas.length) return null;
  return <Section title="Marked areas"><div className="chips">
    {areas.map(area => <button type="button" key={area.id} aria-pressed={area.id === selected}
      onClick={() => select(area.id)}>Area {area.number}</button>)}
  </div>{children}</Section>;
}
