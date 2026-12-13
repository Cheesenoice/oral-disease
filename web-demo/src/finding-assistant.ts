import type { Box, Finding } from './findings';
export const sampleThreshold = 0.25;

export type FindingContext = {
  active: Finding;
  original?: Finding;
  mapAvailable: boolean;
};

const regionNotes: Record<string, string> = {
  Caries: 'The sample flags a spot on a tooth surface for possible decay. Compare the original view for shadows, stains or reflections.',
  Calculus: 'The sample flags an area near the gumline for possible tartar. Compare the original view for glare and the visibility of the tooth surface.',
  Gingiva: 'The sample flags a segment of the gumline. Check whether lighting or color variation affects what you can see.',
  Crowding: 'The sample flags adjacent teeth that appear to overlap. Check whether the camera angle exaggerates the overlap.',
  Spacing: 'The sample flags the gap between the front teeth. Compare both tooth edges in the original view. The box does not measure the gap or explain its cause.',
};

function describeBox(box: Box): string {
  return ['left', 'top', 'width', 'height'].map((name, index) =>
    name + ' ' + Math.round(box[index] * 100) + '%').join(', ');
}

export function answerAboutFinding(question: string, { active, original, mapAvailable }: FindingContext): string {
  const text = question.toLowerCase();
  const area = 'Area ' + active.number;
  const location = original
    ? 'The original detector box is ' + describeBox(original.box) + '. ' +
      (original.box.some((value, index) => value !== active.box[index])
        ? 'The current review box is ' + describeBox(active.box) + '. '
        : 'The review box matches it. ')
    : 'The dentist’s box is ' + describeBox(active.box) + '. ';
  const coordinates = location + 'All coordinates are relative to the upright photo. Left and top are measured from its top-left corner.';
  const score = original?.score;
  const confidence = score === undefined
    ? area + ' was added by the dentist, so there is no detector confidence or threshold for this box.'
    : area + ' scored ' + score.toFixed(2) + ' against a demo threshold of ' + sampleThreshold.toFixed(2) +
      '. The score belongs to the original detector box. It describes model support for the candidate. Clinical probability and severity require separate evidence.';
  const region = original ? regionNotes[original.detector] ?? 'Inspect the marked region in the upright original photo.'
    : 'This region was added during the review. Inspect the original photo and use the clinician’s notes for its rationale.';

  if (/heat.?map|attribution|\bxai\b|grad.?cam/.test(text)) {
    return mapAvailable
      ? 'The illustrative overlay is attached to the original detector region. You can toggle it in Attribution. The fixture simulates how an attribution layer would look.'
      : 'Attribution is unavailable for this finding. The original photo and box are available for visual review.';
  }
  if (/confidence|score|threshold|probability|calibrat|percent sure|severity/.test(text)) return confidence;
  if (/source|who added/.test(text)) return original
    ? area + ' comes from the ' + original.detector + ' detector fixture. ' + confidence
    : confidence;
  if (/coordinat|adjust|edit|\bx\b|\by\b|width|height|location|where/.test(text)) return coordinates;
  if (/why|mark|see|explain|verify|check|region|box/.test(text)) return area + '. ' + region + ' ' + coordinates;
  return area + ' · ' + active.label + '. ' + confidence + ' ' + region + ' Ask about the box coordinates, confidence or attribution for more detail.';
}
