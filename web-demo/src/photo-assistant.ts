import type { Finding } from './findings';
import type { Scenario } from './model';

export const photoRegionExplanations: Record<string, string> = {
  Caries: 'a spot the sample detector marked for possible tooth decay',
  Calculus: 'a spot near the gumline marked for possible tartar',
  Gingiva: 'a section of gum marked for possible signs of inflammation',
  Crowding: 'a spot where nearby teeth appear to overlap in the sample',
  Spacing: 'the gap between the front teeth in the sample',
};

export function answerAboutPhoto(question: string, scenario: Scenario, findings: Finding[], selected?: string): string {
  const text = question.toLowerCase();
  if (/diagnos|do i (have|need)|serious|sever|treat|braces|urgent|cure/.test(text)) {
    return 'A dentist can review this area with you and discuss whether you need treatment. Choose “Take a question to a dentist” below to prepare a message for the clinic.';
  }
  if (scenario === 'failed') return 'The photo check did not finish. Try the check again before interpreting the result.';
  if (scenario === 'blur' || scenario === 'frame') {
    return scenario === 'blur'
      ? 'This sample is blurred. Hold your phone still, use good light and tap to focus before retaking the photo.'
      : 'The teeth are off-center in this sample. Center your front teeth and retake the photo straight on.';
  }
  if (!findings.length) {
    return 'No areas were marked in this sample. The check covers what is visible in the photo. If you are concerned about a specific spot, ask your dentist to review it.';
  }

  const number = text.match(/\b(?:area|box|region)\s*#?\s*(\d+)\b/);
  const area = number ? findings.find(item => item.number === Number(number[1])) :
    /this area|that area|this box/.test(text) ? findings.find(item => item.id === selected) :
    findings.find(item =>
      (item.detector === 'Spacing' && /\bgap\b/.test(text)) ||
      (item.detector === 'Caries' && /decay|caries|cavity/.test(text)) ||
      (item.detector === 'Calculus' && /tartar|calculus/.test(text)) ||
      (item.detector === 'Gingiva' && /\bgums?\b|gumline|inflammation/.test(text)) ||
      (item.detector === 'Crowding' && /crowd|overlap/.test(text)));
  if (area) return 'Area ' + area.number + ' shows ' + photoRegionExplanations[area.detector] + '. You can tap that box in the photo results to point it out to your dentist.';
  if (number) return 'That area is not marked in this sample. Available areas: ' + findings.map(item => item.number).join(', ') + '.';
  if (/retake|better photo|clearer|light|blur/.test(text)) {
    return 'Use even light, hold the phone steady and keep the nearby teeth in frame. A straight-on view is useful for showing the front teeth.';
  }
  if (/next|dentist|book|what should i do/.test(text)) {
    return 'Choose “Take a question to a dentist” below. You can edit your question and review the attached photo before sending it.';
  }
  if (/mark|summar|see|find|show|photo|box/.test(text)) {
    return findings.map(item => 'Area ' + item.number + ' shows ' + photoRegionExplanations[item.detector] + '.').join(' ');
  }
  return 'I can explain the boxes in this sample, summarize what was marked or help you take a clearer photo. For a personal assessment, send your question to a dentist.';
}
