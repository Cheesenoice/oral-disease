import { ChatSheet } from './chat-sheet';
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

  return <ChatSheet title="Photo AI assistant" subject="photo" prompts={prompts}
    triggerDetail="Instant, private explanation" onAskDentist={onAskDentist}
    answerQuestion={query => answerAboutPhoto(query, scenario, findings, selected)}
    source={<>
      <img src={media('mouth')} alt="Current sample photo" className={'example-' + scenario}/>
      <div><strong>{area ? 'Area ' + area.number + ' selected' : 'Current photo result'}</strong>
        <p>Instant demo replies. This chat stays on your device.</p></div>
    </>}/>;
}
