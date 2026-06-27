export const meta = {
  name: 'jlpt-article-repair',
  description: 'Repair articles that miss some assigned vocab/grammar — revise prose to embed every missing item while staying <5min and list-free',
  phases: [
    { title: 'Repair', detail: 'one agent per failing article embeds the missing items' },
  ],
}

// args: { ids: ["N2-01", ...] }   (only the failing ones)
const ids = args.ids

const ARTICLE_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    title_jp: { type: 'string' },
    title_en: { type: 'string' },
    body_jp: { type: 'string', description: 'revised Japanese prose body embedding ALL previously-missing items, still <1800 chars, sentences only, no lists' },
    translation_zh: { type: 'string', description: 'updated full Simplified-Chinese translation' },
  },
  required: ['id', 'title_jp', 'title_en', 'body_jp', 'translation_zh'],
}

phase('Repair')

const results = await parallel(ids.map((id) => () => {
  const prompt = `You are REPAIRING one JLPT article (id: ${id}) so it embeds EVERY assigned vocabulary word and grammar pattern.

STEP 1 — read the current article: open articles/${id}.md . The Japanese body is inside the \`\`\`japanese fence; there is also a ## 中文翻译 section.
STEP 2 — read what is still MISSING: open reference/repair_needs.json and find the entry keyed "${id}". It lists:
   - vocab_missing: [[surface, reading], ...]  — words NOT yet present
   - grammar_missing: [{pattern, cores}, ...]  — grammar patterns NOT yet present (you must include at least one Japanese "core" fragment of each)

STEP 3 — rewrite body_jp so that, IN ADDITION to everything it already covers, every missing word (its exact surface OR exact reading as a substring) and every missing grammar core now appears, used naturally inside real sentences. You may extend or lightly restructure the story, but:
   - Keep it natural connected PROSE. NO 【】 headers, NO bullet/word lists, NO long 、-separated runs of bare nouns.
   - Keep body_jp UNDER 1800 Japanese characters (a <5-min read). Tighten existing sentences if needed to make room.
   - Keep the same topic/title where possible.
STEP 4 — update translation_zh to match the new body_jp (full natural Simplified-Chinese translation).

Verify mentally that EVERY item in vocab_missing and grammar_missing for ${id} now appears in body_jp. Return the structured object. body_jp = pure Japanese prose, no code fences, no trailing word list.`
  return agent(prompt, { label: id, phase: 'Repair', schema: ARTICLE_SCHEMA })
    .then((r) => (r ? { ...r, id } : null))
}))

return results.filter(Boolean)
