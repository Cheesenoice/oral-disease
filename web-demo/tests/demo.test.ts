import { test } from 'node:test';
import assert from 'node:assert/strict';
import { initialState, update, slots } from '../src/model.ts';
import { findingsFor, patientAreas } from '../src/findings.ts';
import { migrate } from '../src/migration.ts';
import { answerAboutPhoto } from '../src/photo-assistant.ts';
import { answerAboutFinding } from '../src/finding-assistant.ts';

test('dentist responses distinguish detector evidence from edited and manual boxes', () => {
  const [, original, manual] = findingsFor('alignment', true);
  const active = { ...original, box: [.30, .32, .10, .23] } as const;
  const context = { active, original, mapAvailable: true };
  assert.match(answerAboutFinding('What does the confidence score mean?', context), /0\.78.*0\.25/);
  assert.match(answerAboutFinding('Where is the box?', context), /left 46%.*left 30%/);
  assert.match(answerAboutFinding('Why is this region marked?', context), /gap/);
  assert.match(answerAboutFinding('Explain the heatmap', context), /illustrative overlay/i);
  assert.match(answerAboutFinding('What is the confidence?', { active: manual, mapAvailable: false }), /added by the dentist/i);
});

test('photo answers use the current sample and handle unfinished analysis separately', () => {
  assert.match(answerAboutPhoto('What is Area 2?', 'alignment', findingsFor('alignment')), /gap/i);
  assert.match(answerAboutPhoto('What is Area 2?', 'health', findingsFor('health')), /tartar/i);
  assert.match(answerAboutPhoto('What was marked?', 'failed', []), /did not finish/i);
  assert.match(answerAboutPhoto('What was marked?', 'clear', []), /no areas/i);
  assert.match(answerAboutPhoto('Do I need braces?', 'alignment', findingsFor('alignment')), /dentist/i);
});

test('legacy system labels migrate while patient text stays verbatim', () => {
  const state = initialState();
  const concern = 'Tôi muốn hỏi về tình trạng nướu.';
  const legacy = { ...state, cases: [{ ...state.cases[0], concern, service: 'Khám tổng quát',
    events: [{ label: 'Đã đến khám', at: '2026-11-26T02:00:00Z' }] }] };
  const [entry] = migrate(legacy as unknown as typeof state).cases;
  assert.equal(entry.service, 'exam');
  assert.equal(entry.events[0].kind, 'attended');
  assert.equal(entry.concern, concern);
});

test('patient geometry omits model evidence and only uses signed revisions', () => {
  const original = findingsFor('alignment');
  const entry = { published: { 'front-2': { box: [0.3, 0.2, 0.1, 0.1] } } } as const;
  const area = patientAreas(original, entry.published)[1];
  assert.deepEqual(area, { id: 'front-2', number: 2, box: [0.3, 0.2, 0.1, 0.1] });
  assert.notDeepEqual(original[1].box, area.box);
});

test('a consented case has a stable ID and can complete a cross-role visit', () => {
  const entry = { type: 'submit', id: 'DS-2000', scenario: 'alignment', concern: 'Tư vấn khe thưa', contact: 'Sau 18 giờ' } as const;
  const initial = initialState();
  assert.throws(() => update(initial, { ...entry, consent: false }));
  let state = update(initial, { ...entry, consent: true });
  assert.equal(update(state, { ...entry, consent: true }), state);
  state = update(state, { type: 'review', id: entry.id, reply: 'Gửi thêm ảnh', requestPhoto: true });
  state = update(state, { type: 'addPhoto', id: entry.id });
  assert.equal(state.cases[0].stage, 'new');
  state = update(state, { type: 'review', id: entry.id, reply: 'Mời bạn tư vấn', requestPhoto: false });
  state = update(state, { type: 'request', id: entry.id });
  state = update(state, { type: 'offer', id: entry.id, slot: slots[0].id });
  state = update(state, { type: 'confirm', id: entry.id });
  state = update(state, { type: 'attendance', id: entry.id, attended: true });
  state = update(state, { type: 'draft', id: entry.id, text: 'Tư vấn phương án', fee: '500.000 đ', care: 'Xem hướng dẫn của bác sĩ' });
  assert.equal(state.cases[0].draft?.fee, '500.000 đ');
  assert.equal(state.cases[0].proposal, undefined);
  state = update(state, { type: 'proposal', id: entry.id, text: 'Tư vấn phương án', fee: '500.000 đ', care: 'Xem hướng dẫn của bác sĩ' });
  assert.equal(state.cases[0].draft, undefined);
  assert.equal(state.cases[0].proposal?.care, 'Xem hướng dẫn của bác sĩ');
  state = update(state, { type: 'decision', id: entry.id, decision: 'deferred' });
  assert.equal(state.cases[0].proposal?.decision, 'deferred');
  state = update(state, { type: 'decision', id: entry.id, decision: 'declined' });
  assert.equal(state.cases[0].callback, '');
  assert.equal(state.cases[0].appointment?.status, 'attended');
});

test('direct booking needs no photo, and a booked time cannot be double confirmed', () => {
  let state = initialState();
  for (const id of ['DS-2001', 'DS-2002']) {
    state = update(state, { type: 'direct', id, service: 'Khám tổng quát', contact: 'Buổi chiều' });
    state = update(state, { type: 'offer', id, slot: slots[0].id });
  }
  state = update(state, { type: 'confirm', id: 'DS-2001' });
  assert.throws(() => update(state, { type: 'confirm', id: 'DS-2002' }));
  state = update(state, { type: 'cancel', id: 'DS-2001' });
  state = update(state, { type: 'confirm', id: 'DS-2002' });
  assert.equal(state.cases.find(entry => entry.id === 'DS-2002')?.scenario, undefined);
});
