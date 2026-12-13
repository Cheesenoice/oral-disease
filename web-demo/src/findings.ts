import type { Scenario } from './model';

export type Box = readonly [left: number, top: number, width: number, height: number];
export type Area = { id: string; number: number; box: Box };
export type Finding = Area & { label: string; detector: string; score?: number };
export type Revision = { box?: Box; decision?: 'kept' | 'dismissed' };
export type Revisions = Record<string, Revision>;

const health: Finding[] = [
  { id: 'front-1', number: 1, box: [.66, .55, .13, .22], label: 'Suspected caries', detector: 'Caries', score: .83 },
  { id: 'front-2', number: 2, box: [.35, .62, .19, .17], label: 'Visible calculus', detector: 'Calculus', score: .68 },
  { id: 'front-3', number: 3, box: [.29, .24, .18, .18], label: 'Signs of gingival inflammation', detector: 'Gingiva', score: .61 },
];
const alignment: Finding[] = [
  { id: 'front-1', number: 1, box: [.42, .50, .15, .23], label: 'Crowding', detector: 'Crowding', score: .86 },
  { id: 'front-2', number: 2, box: [.46, .32, .10, .23], label: 'Spacing', detector: 'Spacing', score: .78 },
];
const observation: Finding = {
  id: 'front-dentist', number: 4, box: [.25, .37, .15, .19],
  label: 'Dentist observation', detector: 'Added by dentist',
};

export function findingsFor(scenario?: Scenario, added = false): Finding[] {
  const detections = scenario === 'health' ? health : scenario === 'alignment' ? alignment :
    scenario === 'overlap' ? [alignment[0], { ...alignment[1], box: [.46, .51, .10, .19] } as Finding] : [];
  return added ? [...detections, observation] : detections;
}

export function reviseAreas<T extends Area>(areas: T[], revisions: Revisions = {}): T[] {
  return areas.map(area => ({ ...area, box: revisions[area.id]?.box ?? area.box }));
}

export function patientAreas(areas: Finding[], published: Revisions = {}, legacyRemoved: number[] = []): Area[] {
  return reviseAreas(areas, published)
    .filter(area => published[area.id]?.decision !== 'dismissed' &&
      (published[area.id]?.decision === 'kept' || !legacyRemoved.includes(area.number - 1)))
    .map(({ id, number, box }) => ({ id, number, box }));
}

export const retakeGuides = {
  front: 'Center your front teeth and hold the phone straight ahead.',
  glare: 'Move away from direct light and make sure the gumline is visible.',
  blur: 'Hold the phone still and tap to focus before taking the photo.',
};
export type Retake = keyof typeof retakeGuides;
