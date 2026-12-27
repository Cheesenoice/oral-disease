import { library, sources, vocabulary, type Topic } from './dental-library.ts';

export type Detection = {
  area: number; model: string; label: string; score?: number;
  normalizedXYWH: readonly number[]; photoPosition: string;
};
export function describeArea(b: { label: string; detector?: string; model?: string; score?: number; box?: readonly number[];
  x?: number; y?: number; w?: number; h?: number }, i: number): Detection {
  const normalizedXYWH = b.box ?? [b.x!, b.y!, b.w!, b.h!];
  const [x, y, w, h] = normalizedXYWH;
  const band = (n: number) => n < 1/3 ? 0 : n < 2/3 ? 1 : 2;
  const photoPosition = ['top', 'middle', 'bottom'][band(y + h/2)] + ' ' + ['left', 'center', 'right'][band(x + w/2)];
  return { area: i + 1, model: (b.detector ?? b.model ?? '').toLowerCase(), label: b.label, score: b.score,
    normalizedXYWH, photoPosition };
}

const topics = Object.keys(vocabulary) as Topic[];
const fold = (s: string) => ' ' + s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '')
  .replace(/đ/g, 'd').replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
const matched = (s: string, terms: string) => terms.split('|').filter(term => s.includes(' ' + term + ' '));
const hits = (s: string, terms: string) => matched(s, terms).length > 0;
function namedTopics(text: string) {
  const q = fold(text);
  return topics.filter(t => hits(q, vocabulary[t]) || (t === 'caries' && /\bsâu\b/iu.test(text) && !hits(q, 'tui sau|do sau')) ||
    (t === 'gingiva' && /\blợi(?=\s|$|[?!.,])/iu.test(text)));
}

export function retrieve(query: string, detections: Detection[], focus = '', previous: Topic[] = []) {
  const start = performance.now();
  const q = fold(query);
  const explicit = namedTopics(query);
  const requestedArea = q.match(/ (?:area|box|vung|khung) (\d+) /)?.[1];
  const selected = detections.find(d => d.area === Number(requestedArea));
  const prior = previous.filter(t => topics.includes(t));
  const fromFocus = namedTopics(focus);
  const contextual = topics.filter(t => detections.some(d => d.model === t));
  const active = explicit.length ? explicit : selected ? namedTopics(selected.model) :
    hits(q, 'which teeth were marked|what was marked') && contextual.length ? contextual :
    prior.length ? prior : fromFocus.length ? fromFocus : contextual;
  const ranked = library.map(card => {
    const terms = matched(q, card.tags);
    const score = terms.reduce((sum, phrase) => sum + phrase.split(' ').length, 0);
    return { card, terms, score: card.id === 'urgent' ? (score ? 100 : -1) :
      card.topics.some(t => active.includes(t)) ? score * 3 + 1 : -1 };
  }).filter(item => item.score > 0).sort((a,b) => b.score - a.score);
  // Reserve one result per relevant finding, then fill by intent overlap.
  const picked = new Set(ranked.filter(r => r.score === 100));
  for (const topic of active) {
    const best = ranked.find(r => r.card.topics.includes(topic));
    if (best) picked.add(best);
  }
  for (const item of ranked) if (picked.size < 6) picked.add(item);
  const chosen = ranked.filter(r => picked.has(r));
  const evidence = chosen.map(({ card: { id, en } }) => ({ id, fact: en }));
  const trace = {
    elapsedMs: performance.now() - start, scanned: library.length, eligible: ranked.length,
    hits: chosen.map(({ card, score, terms }) => ({ id: card.id, score, terms })),
  };
  const matching = detections.filter(d => active.some(t => t === d.model));
  const located = hits(q, 'where|which tooth|which teeth|position|location|o dau|cho nao|rang nao|ben nao|vi tri|vung nao|chi toi|chi cho toi');
  const areas = requestedArea ? selected && (!explicit.length || matching.includes(selected)) ? [selected.area] : [] :
    located ? matching.map(d => d.area) : [];
  return { topics: active, areas, evidence, trace };
}

type Region = { area: number; arch: string; toothGroup: string; observation: string };
export type Memory = { imageAnalysis: string; modelAnalysis: string; regions: Region[]; conversation: string; requestedLanguage: string };
export type Part = { text: string; card?: string };
export type Trace = ReturnType<typeof retrieve>['trace'];
export type Turn = { question: string; parts: Part[]; areas: number[]; trace?: Trace };
export type Session = { memory?: Memory; turns: Turn[]; topics: Topic[] };
export const emptySession = (): Session => ({ turns: [], topics: [] });
export function reference(part: Part) {
  const card = library.find(c => c.id === part.card && (part.text === c.en || part.text === c.vi));
  return card && sources[card.source];
}

export function rankDocuments(turn: Turn) {
  const cited = turn.parts.filter(p => reference(p)).map(p => p.card);
  const urls = [...new Set(turn.parts.map(reference).filter(Boolean).map(d => d!.url))];
  const groups = new Map<string, { doc: typeof sources[keyof typeof sources]; score: number;
    number: number; rows: (Trace['hits'][number] & { cited: boolean })[] }>();
  for (const hit of turn.trace?.hits ?? []) {
    const card = library.find(c => c.id === hit.id);
    if (!card) continue;
    const doc = sources[card.source];
    const group = groups.get(doc.url) ?? { doc, score: 0, number: urls.indexOf(doc.url) + 1, rows: [] };
    group.score = Math.max(group.score, hit.score);
    group.rows.push({ ...hit, cited: cited.includes(hit.id) });
    groups.set(doc.url, group);
  }
  return [...groups.values()].sort((a,b) => b.score - a.score);
}

export function parseReply(raw: string, query: string, session: Session, detections: Detection[], retrieval: ReturnType<typeof retrieve>): Session {
  const result = JSON.parse(raw);
  const next = result.context;
  const valid = (s: unknown): s is string => typeof s === 'string' && !!s.trim();
  if (![next.imageAnalysis, next.modelAnalysis, next.conversation].every(valid) || !valid(result.answer)) throw new Error();
  // Only immutable local sentences can receive badges. Never parse a citation from model prose.
  const parts: Part[] = [{ text: result.answer.replace(/\[[\d,\s-]+\]/g, '').trim().slice(0, 2000) }];
  const seen = new Set<string>();
  for (const id of result.evidenceIds ?? []) {
    const card = library.find(c => c.id === id);
    if (!card || seen.has(id) || !retrieval.evidence.some(c => c.id === id)) continue;
    seen.add(id);
    parts.push({ card: id, text: result.language === 'vi' ? card.vi : card.en });
    if (seen.size === 3) break;
  }
  const regions = session.memory?.regions ?? detections.map(({area}) => {
    const r = next.regions?.find((item: Region) => item.area === area);
    return { area, arch: r?.arch ?? 'unknown', toothGroup: r?.toothGroup ?? 'unknown',
      observation: valid(r?.observation) ? r.observation.slice(0, 180) : 'No further visual detail recorded.' };
  });
  const memory = { imageAnalysis: session.memory?.imageAnalysis ?? next.imageAnalysis.slice(0, 1800),
    modelAnalysis: session.memory?.modelAnalysis ?? next.modelAnalysis.slice(0, 1800), regions,
    conversation: next.conversation.slice(0, 2400), requestedLanguage: String(next.requestedLanguage ?? '').slice(0, 60) };
  const turn = { question: query, parts, areas: retrieval.areas, trace: retrieval.trace };
  return { memory, topics: retrieval.topics, turns: [...session.turns, turn].slice(-40) };
}
