export const meta = {
  name: 'jlpt-multi-article-gen',
  description: 'Generate 49 short (<5min) JLPT articles, each embedding its assigned vocab+grammar in real sentences, no word lists',
  phases: [
    { title: 'Draft', detail: 'one agent per article writes an embedded-vocab short story' },
  ],
}

// args: { ids: ["N5-01", ...] }
// Each agent reads its own assignment from reference/assignments.json (agents have file access).
const ids = args.ids

const ARTICLE_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    title_jp: { type: 'string', description: 'short Japanese title' },
    title_en: { type: 'string', description: 'short English gloss of the title' },
    body_jp: { type: 'string', description: 'the Japanese article body — prose sentences only, every assigned word and grammar pattern embedded, NO bracketed lists, NO 【】 headers, under 1800 chars' },
    translation_zh: { type: 'string', description: 'full Simplified-Chinese translation of body_jp' },
  },
  required: ['id', 'title_jp', 'title_en', 'body_jp', 'translation_zh'],
}

phase('Draft')

const results = await parallel(ids.map((id) => () => {
  const prompt = `You are writing ONE short JLPT Japanese reading article (id: ${id}).

FIRST, read your assignment: open the file reference/assignments.json and find the entry keyed "${id}". It has: level, vocab (array of [surface, reading] pairs), grammar (array of {pattern, meaning, cores}). Those are the EXACT items you must embed. Read it carefully before writing.

GOAL: a natural, readable mini-story or essay where EVERY assigned vocabulary word and EVERY assigned grammar pattern is used INSIDE a real sentence. This must read as connected prose, NOT a word list.

HARD RULES:
1. Embed ALL assigned vocab words. A word counts as covered only if its EXACT written surface OR its EXACT reading (kana) from the assignment appears as a substring of body_jp. Prefer the written surface verbatim. Use each word naturally in a sentence.
2. Embed ALL assigned grammar patterns: for each, at least one of its listed Japanese "core" fragments must literally appear in body_jp, used grammatically correctly.
3. body_jp MUST be < 1800 Japanese characters (a <5-minute read). Be economical: pack multiple assigned words per sentence where natural.
4. NO LISTS. Do NOT use 【...】 section headers, bullet points, or comma-separated enumerations of words. It must be sentences. Avoid long 、-separated runs of bare nouns; put nouns into clauses with verbs/particles.
5. Coherent topic. Pick a theme that naturally hosts the assigned words. Keep register consistent with the level (N5/N4 simple polite or plain; N3 everyday; N2 formal; N1 literary/formal).
6. Provide a full natural Simplified-Chinese translation in translation_zh.

You MAY verify your own coverage before returning by running:
  python3 scripts/verify_article.py ${id}
but the article file does not exist yet on disk, so instead self-check mentally against the assignment list. Return the structured object. body_jp = pure Japanese prose (sentences end with 。). Do NOT wrap in code fences. Do NOT append the vocabulary as a trailing list.`
  return agent(prompt, { label: id, phase: 'Draft', schema: ARTICLE_SCHEMA })
    .then((r) => (r ? { ...r, id } : null))
}))

return results.filter(Boolean)
