import { ChatSheet } from './chat-sheet';
import { describeArea } from './chat-evidence';
import { findingsFor } from './findings';
import type { Scenario } from './model';
import { answerAboutPhoto } from './photo-assistant';
import { media } from './ui';

export function PhotoChat({ scenario, selected, onAskDentist }: { scenario: Scenario; selected?: string; onAskDentist: (text: string) => void }) {
  const findings = findingsFor(scenario);
  const area = findings.find(item => item.id === selected);
  const prompts = [
    'What was marked?',
    ...(area ? ['What is Area ' + area.number + '?'] : []),
    'How can I take a clearer photo?',
  ];

  return <ChatSheet photo={media('mouth')} detections={findings.map(describeArea)} title="Photo AI assistant" subject="photo" prompts={prompts}
    context={'Demo photo: ' + (area?.label ?? findings.map(f => f.label).join(', '))}
    triggerDetail="Explore this sample result" onAskDentist={onAskDentist}
    answerQuestion={query => answerAboutPhoto(query, scenario, findings, selected)}
    source={<>
      <img src={media('mouth')} alt="Current sample photo" className={'example-' + scenario}/>
      <div><strong>{area ? 'Area ' + area.number + ' selected' : 'Current photo result'}</strong>
        <p>Sample result · {area?.label ?? findings.map(f => f.label).join(', ')}</p></div>
    </>}/>;
}

export function ScanChat({ photo, boxes, selected, onAskDentist, scanId, role = 'patient' }: {
  scanId?: string; role?: 'patient' | 'dentist';
  photo: string; boxes: Parameters<typeof describeArea>[0][]; selected?: number; onAskDentist?: (text: string) => void;
}) {
  const summary = selected !== undefined && boxes[selected]
    ? 'Area ' + (selected + 1) + ' · ' + boxes[selected].label + ' · model score ' + Math.round((boxes[selected].score ?? 0) * 100) + '%'
    : boxes.length ? boxes.length + ' marked regions · ' + [...new Set(boxes.map(box => box.label))].join(', ') : 'No regions marked';
  const detections = boxes.map(describeArea);
  return <ChatSheet key={scanId} scope={scanId && role + ':' + scanId} photo={photo} detections={detections} title="Ask about this scan" subject="photo" context={summary}
    triggerDetail="Ask about the photo and marked areas" onAskDentist={onAskDentist}
    source={<div><strong>{summary}</strong><p>For education only.</p></div>}
    prompts={['What was marked?', ...(boxes.length ? ['Which teeth were marked?'] : []), 'What does the score mean?', 'What should I ask my dentist?']}
    answerQuestion={q => /score|confidence/i.test(q) ? 'A score reflects detector confidence. It cannot confirm a diagnosis.'
      : /dentist/i.test(q) ? 'Ask which areas need an examination and whether another view would help.'
      : summary + '. A scan may miss findings. For a personal assessment, share the result with a dentist.'}/>;
}
