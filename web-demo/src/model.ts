import type { Retake, Revisions } from './findings';

export type Scenario = 'health' | 'alignment' | 'blur' | 'frame' | 'clear' | 'failed' | 'overlap';
export type Decision = 'accepted' | 'deferred' | 'declined';
export type Stage = 'new' | 'photo' | 'reviewed' | 'booking';
export type AppointmentStatus = 'offered' | 'confirmed' | 'attended' | 'missed' | 'cancelled';
export const eventLabels = {
  "received": "Clinic received your request",
  "assignment": "Assignment updated",
  "photo-request": "Another photo requested",
  "review": "Dentist replied",
  "photo-added": "Sample photo added",
  "request": "Appointment requested",
  "offer": "Reception offered a time",
  "confirmed": "Appointment confirmed",
  "attended": "Visit completed",
  "missed": "Missed visit",
  "cancelled": "Appointment cancelled",
  "rescheduled": "New time requested",
  "proposal": "Dentist sent a treatment proposal",
  "accepted": "Proposal accepted",
  "deferred": "Considering proposal",
  "declined": "Proposal declined",
  "callback": "Callback updated",
  "question": "Question sent to clinic",
  "recall": "Follow-up visit requested"
} as const;
export type Event = { kind: keyof typeof eventLabels; at: string };
type Estimate = { text: string; fee: string; care: string };
export type Case = {
  id: string;
  name: string;
  scenario?: Scenario;
  concern: string;
  contact: string;
  service: string;
  patient: boolean;
  priority: boolean;
  owner: string;
  stage: Stage;
  views: number;
  removed: number[];
  reply: string;
  reviewedAt?: string;
  appointment?: { slot: string; status: AppointmentStatus };
  draft?: Estimate;
  proposal?: Estimate & { decision?: Decision };
  callback: string;
  messages: string[];
  areaId?: string;
  areaQuestions?: { areaId: string; text: string }[];
  replyArea?: string;
  retake?: Retake;
  published?: Revisions;
  publishedObservation?: boolean;
  reviewDraft?: { note: string; revisions: Revisions; observation: boolean; areaId?: string };
  signedReviews?: { at: string; areaId?: string; revisions: Revisions }[];
  events: Event[];
};
export type State = { cases: Case[]; blocked: string[]; saved: Scenario[] };
const localDateKey = (date: Date) => [date.getFullYear(), String(date.getMonth() + 1).padStart(2, '0'), String(date.getDate()).padStart(2, '0')].join('-');
const slotDay = new Intl.DateTimeFormat('en-GB', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'Asia/Ho_Chi_Minh' });
export const slots = (() => {
  const result: { id: string; date: string; day: string; time: string }[] = [];
  const start = new Date(); start.setHours(0, 0, 0, 0);
  for (let offset = 0; offset < 60; offset++) {
    const date = new Date(start); date.setDate(start.getDate() + offset);
    if (date.getDay() === 0) continue;
    const key = localDateKey(date);
    const times = date.getDay() === 6 ? ['09:00', '10:30'] : ['09:00', '10:30', '14:00', '16:30'];
    for (const time of times) result.push({ id: `${key}-${time.replace(':', '')}`, date: key, day: slotDay.format(date), time });
  }
  return result;
})();

export const services = [
  { id: 'exam', title: 'General examination', description: 'Review your teeth and gums with a dentist.', duration: '30 min', fee: 'VND 200,000' },
  { id: 'cleaning', title: 'Dental cleaning', description: 'Discuss tartar and your oral care routine.', duration: '35 min', fee: 'VND 300,000' },
  { id: 'orthodontics', title: 'Orthodontic consultation', description: 'Discuss crowding, spacing and available options.', duration: '45 min', fee: 'VND 250,000' },
];

export const serviceInfo = (id: string) => services.find(service => service.id === id);

export const scenarios: Record<Scenario, { title: string; tags: string[]; problem?: string }> = {
  health: { title: 'Dental health', tags: ['Suspected caries', 'Visible calculus', 'Signs of gingival inflammation'] },
  alignment: { title: 'Smile alignment', tags: ['Crowding', 'Spacing'] },
  blur: { title: 'Photo is blurred', tags: [], problem: 'Hold the phone still and retake in good light.' },
  frame: { title: 'Photo is off-center', tags: [], problem: 'Center your front teeth and retake straight on.' },
  clear: { title: 'No areas were marked in this photo', tags: [] },
  failed: { title: 'Analysis did not finish', tags: [], problem: 'One detector could not finish. Try the photo check again.' },
  overlap: { title: 'Overlapping marked areas', tags: ['Crowding', 'Spacing'] },
};

const stamp = (kind: Event['kind']): Event => ({ kind, at: new Date().toISOString() });
const baseline = (id: string, concern: string, contact: string, service: string): Case => ({
  id, name: 'Minh Anh', concern, contact, service, patient: true, priority: false, owner: '',
  stage: 'new', views: 0, removed: [], reply: '', callback: '', messages: [],
  events: [stamp('received')],
});

export function initialState(): State {
  return { cases: [], blocked: [], saved: [] };
}

export const taken = (state: State, slot: string, except?: string) => state.blocked.includes(slot) ||
  state.cases.some(entry => entry.id !== except && entry.appointment?.slot === slot &&
    (entry.appointment.status === 'confirmed' || entry.appointment.status === 'attended'));

type EventAction =
  | { type: 'askDentist'; id: string; concern: string; contact: string }
  | { type: 'submit'; id: string; scenario: Scenario; consent: boolean; concern: string; contact: string; areaId?: string }
  | { type: 'direct'; id: string; service: string; contact: string }
  | { type: 'save'; scenario: Scenario }
  | { type: 'unsave'; index: number }
  | { type: 'block'; slot: string }
  | { type: 'review'; id: string; reply: string; requestPhoto: boolean; areaId?: string; retake?: Retake; revisions?: Revisions; observation?: boolean }
  | ({ type: 'reviewDraft'; id: string } & NonNullable<Case['reviewDraft']>)
  | { type: 'removeFinding'; id: string; index: number }
  | { type: 'assign'; id: string; owner: string; priority: boolean }
  | { type: 'offer'; id: string; slot: string }
  | { type: 'attendance'; id: string; attended: boolean }
  | ({ type: 'proposal' | 'draft'; id: string } & Estimate)
  | { type: 'decision'; id: string; decision: Decision }
  | { type: 'callback'; id: string; date: string }
  | { type: 'message'; id: string; text: string; areaId?: string }
  | { type: 'addPhoto' | 'request' | 'confirm' | 'cancel' | 'reschedule' | 'recall'; id: string };
export type Action = EventAction;

export function update(state: State, action: Action): State {
  switch (action.type) {
    case 'askDentist': {
      if (state.cases.some(entry => entry.id === action.id)) return state;
      const entry = baseline(action.id, action.concern, action.contact, services[0].id);
      return { ...state, cases: [entry, ...state.cases] };
    }
    case 'save':
      return { ...state, saved: [action.scenario, ...state.saved] };
    case 'unsave':
      return { ...state, saved: state.saved.filter((_, index) => index !== action.index) };
    case 'block':
      return { ...state, blocked: state.blocked.includes(action.slot)
        ? state.blocked.filter(slot => slot !== action.slot) : [...state.blocked, action.slot] };
    case 'submit': {
      if (!action.consent) throw Error('Agree to share the photo before sending.');
      if (state.cases.some(entry => entry.id === action.id)) return state;
      const service = action.scenario === 'alignment' || action.scenario === 'overlap' ? services[2].id : services[0].id;
      const entry = baseline(action.id, action.concern, action.contact, service);
      return { ...state, cases: [{ ...entry, scenario: action.scenario, views: 1, areaId: action.areaId }, ...state.cases] };
    }
    case 'direct': {
      if (state.cases.some(entry => entry.id === action.id)) return state;
      const entry = baseline(action.id, 'Direct booking', action.contact, action.service);
      return { ...state, cases: [{ ...entry, stage: 'booking' }, ...state.cases] };
    }
  }

  const cases = state.cases.map(entry => {
    if (entry.id !== action.id) return entry;
    const log = (kind: Event['kind'], change: Partial<Case>) => ({ ...entry, ...change, events: [...entry.events, stamp(kind)] });
    switch (action.type) {
      case 'assign': return log('assignment', { owner: action.owner, priority: action.priority });
      case 'reviewDraft':
        return { ...entry, reviewDraft: { note: action.note, revisions: action.revisions, observation: action.observation, areaId: action.areaId } };
      case 'review': return log(action.requestPhoto ? 'photo-request' : 'review', {
        stage: action.requestPhoto ? 'photo' : entry.stage === 'booking' ? 'booking' : 'reviewed',
        reply: action.reply, owner: 'Dr. Thanh An',
        replyArea: action.areaId,
        retake: action.requestPhoto ? action.retake ?? 'front' : undefined,
        published: action.requestPhoto ? entry.published : action.revisions ?? entry.published,
        publishedObservation: action.requestPhoto ? entry.publishedObservation : action.observation ?? entry.publishedObservation,
        reviewDraft: action.requestPhoto ? entry.reviewDraft : undefined,
        signedReviews: action.requestPhoto ? entry.signedReviews : [...(entry.signedReviews ?? []), {
          at: new Date().toISOString(), areaId: action.areaId, revisions: action.revisions ?? entry.published ?? {},
        }],
        reviewedAt: entry.reviewedAt ?? new Date().toISOString(),
      });
      case 'addPhoto': return log('photo-added', { stage: 'new', views: entry.views + 1 });
      case 'removeFinding': return { ...entry, removed: entry.removed.includes(action.index)
        ? entry.removed.filter(index => index !== action.index) : [...entry.removed, action.index] };
      case 'request': return log('request', { stage: 'booking' });
      case 'offer':
        if (taken(state, action.slot, entry.id)) throw Error('This time is booked. Choose another time.');
        return log('offer', { stage: 'booking', appointment: { slot: action.slot, status: 'offered' } });
      case 'confirm':
        if (entry.appointment?.status !== 'offered') return entry;
        if (taken(state, entry.appointment.slot, entry.id)) throw Error('This time was just booked. Request a different time.');
        return log('confirmed', { appointment: { ...entry.appointment, status: 'confirmed' } });
      case 'attendance':
        if (entry.appointment?.status !== 'confirmed') return entry;
        return log(action.attended ? 'attended' : 'missed', {
          appointment: { ...entry.appointment, status: action.attended ? 'attended' : 'missed' },
        });
      case 'cancel':
      case 'reschedule':
        if (!entry.appointment) return entry;
        return log(action.type === 'cancel' ? 'cancelled' : 'rescheduled', {
          stage: action.type === 'cancel' ? 'reviewed' : 'booking',
          appointment: { ...entry.appointment, status: 'cancelled' },
        });
      case 'draft':
      case 'proposal': {
        if (entry.appointment?.status !== 'attended') return entry;
        const estimate = { text: action.text, fee: action.fee, care: action.care };
        if (action.type === 'draft') return { ...entry, draft: estimate };
        return log('proposal', { proposal: estimate, draft: undefined });
      }
      case 'decision':
        if (!entry.proposal) return entry;
        return log(action.decision, {
          proposal: { ...entry.proposal, decision: action.decision },
          callback: action.decision === 'declined' ? '' : entry.callback,
        });
      case 'callback':
        return entry.proposal?.decision === 'declined' ? entry : log('callback', { callback: action.date });
      case 'message': return log('question', action.areaId ? {
        areaQuestions: [...(entry.areaQuestions ?? []), { areaId: action.areaId, text: action.text }],
        stage: entry.stage === 'reviewed' && !entry.appointment ? 'new' : entry.stage,
      } : { messages: [...entry.messages, action.text] });
      case 'recall': return log('recall', { stage: 'booking', appointment: undefined });
    }
  });
  return { ...state, cases };
}

export function statusOf(entry: Case) {
  if (entry.appointment && !(entry.stage === 'booking' && entry.appointment.status === 'cancelled')) return {
    offered: 'Time offered', confirmed: 'Appointment confirmed', attended: 'Visit completed',
    missed: 'Missed visit', cancelled: 'Appointment cancelled',
  }[entry.appointment.status];
  return { new: 'Awaiting review', photo: 'Another photo requested', reviewed: 'Dentist replied', booking: 'Awaiting a time offer' }[entry.stage];
}
