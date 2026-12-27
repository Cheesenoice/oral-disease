import { test } from 'node:test';
import assert from 'node:assert/strict';
import { describeArea, retrieve, parseReply, emptySession, reference, rankDocuments } from '../src/chat-evidence.ts';
import { library, sources } from '../src/dental-library.ts';

const boxes = ['gingiva', 'caries', 'calculus'].map((model, i) =>
  describeArea({model, label: model, box: [.72, .34, .12, .16]}, i));

test('Document scores reflect retained passages, distinct citations and real phrase hits', () => {
  const query = 'Sâu răng có cần trám?';
  const result = retrieve(query, boxes);
  assert.equal(result.trace.scanned, library.length);
  assert.deepEqual(result.trace.hits.map(h => h.id), result.evidence.map(e => e.id));
  const saved = parseReply(reply, query, emptySession(), boxes, result);
  const docs = rankDocuments(JSON.parse(JSON.stringify(saved.turns[0])));
  assert.equal(docs[0].doc.url, sources.delphi.url);
  assert.equal(docs[0].score, 4);
  assert.deepEqual(docs[0].rows[0].terms, ['tram']);
  assert.equal(docs[0].number, 0);
  assert.equal(docs.find(d => d.doc.url === sources.decay.url)?.number, 1);
  assert.equal(docs.length, 3);
  assert.deepEqual(retrieve('Hello', []).trace.hits, []);
  assert.deepEqual(rankDocuments({question:'Legacy',parts:[],areas:[]}), []);
});
const context = { imageAnalysis: 'Partial arch', modelAnalysis: 'Check Area 2', conversation: 'Initial',
  regions: [{ area: 2, toothGroup: 'molar', arch: 'unknown', observation: 'shadow' }] };
const reply = JSON.stringify({ answer: 'Check this. [88]', context, language: 'vi',
  evidenceIds: ['invented', 'gum_probe', 'decay_check', 'decay_check'] });

test('Every card resolves to a dated document and has unique bilingual text', () => {
  assert.equal(new Set(library.map(c => c.id)).size, library.length);
  for (const c of library) {
    assert.ok(c.en && c.vi && sources[c.source].year && sources[c.source].url.startsWith('https://'));
  }
});
test('Rank intent within each label and prioritize urgent symptoms', () => {
  for (const [query, expected] of [
    ['Sâu răng có cần trám?', 'decay_fill'], ['Lấy cao răng bao lâu một lần?', 'tartar_interval'],
    ['Viêm nướu có túi sâu?', 'gum_depth'], ['Crowding and age', 'crowd_age'],
    ['răng thưa có cần cắt thắng môi?', 'gap_timing'], ['Sâu răng và khó thở', 'urgent'],
  ]) assert.equal(retrieve(query, boxes).evidence[0]?.id, expected, query);
});
test('No fake or unrelated citations, no stale badges', () => {
  const r = retrieve('Răng nào bị sâu?', boxes, 'Gingiva');
  assert.deepEqual(r.areas, [2]);
  assert.equal(boxes[1].photoPosition, 'middle right');
  const s = parseReply(reply, 'Răng nào bị sâu?', emptySession(), boxes, r);
  const parts = s.turns[0].parts;
  assert.equal(parts.length, 2);
  assert.equal(parts[0].text, 'Check this.');
  assert.equal(reference(parts[1]), sources.decay);
  assert.equal(reference({ ...parts[1], text: 'Not in the library' }), undefined);
  assert.deepEqual(retrieve('Where is the decay?', [boxes[0]]).areas, []);
});
test('Restored conversation retains first visual memory and topic over 40 turns', () => {
  let s = parseReply(reply, 'Sâu răng', emptySession(), boxes, retrieve('Sâu răng', boxes));
  const follow = JSON.stringify({ answer:'Here', evidenceIds: [], context: {...context, imageAnalysis:'changed', regions: []} });
  for (let i = 0; i < 45; i++) {
    const r = retrieve('Ở đâu?', boxes, 'Gingiva', s.topics);
    s = parseReply(follow, 'Ở đâu?', JSON.parse(JSON.stringify(s)), boxes, r);
  }
  assert.equal(s.turns.length, 40);
  assert.deepEqual(s.turns.at(-1)?.areas, [2]);
  assert.equal(s.memory?.regions[1].toothGroup, 'molar');
  assert.equal(s.memory?.imageAnalysis, 'Partial arch');
  assert.deepEqual(retrieve('Which teeth were marked?', boxes, '', s.topics).areas, [1,2,3]);
});
