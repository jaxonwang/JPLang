export const meta = {
  name: 'jlpt-article-compress',
  description: 'Compress an over-length article to <1900 Japanese chars while keeping EVERY assigned vocab word and grammar pattern',
  phases: [{ title: 'Compress' }],
}

const ids = args.ids

const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    body_jp: { type: 'string', description: 'compressed Japanese prose, <1900 chars, every assigned item kept, sentences only' },
    translation_zh: { type: 'string' },
  },
  required: ['id', 'body_jp', 'translation_zh'],
}

phase('Compress')

const results = await parallel(ids.map((id) => () => {
  const prompt = `Compress JLPT article ${id} so its Japanese body is UNDER 1900 characters, while KEEPING every assigned vocabulary word and grammar pattern.

STEP 1 — read the current article articles/${id}.md (Japanese body inside the \`\`\`japanese fence) and its assignment in reference/assignments.json (entry "${id}": vocab [[surface,reading]], grammar [{pattern,cores}]).

STEP 2 — rewrite the body to be tighter and shorter:
- It MUST still contain, as literal substrings, every assigned vocab word (its exact written surface OR exact reading) and at least one Japanese core fragment of every assigned grammar pattern.
- Remove redundancy, merge sentences, cut filler — but keep it natural connected PROSE (sentences ending 。). NO lists, NO 【】.
- TARGET: under 1900 Japanese characters (count excludes spaces/newlines). This is the hard requirement — a <5-minute read.

STEP 3 — provide translation_zh: a full Simplified-Chinese translation of the new body.

Before returning, mentally check the character count is < 1900 and that every assigned item is still present. Return the structured object; body_jp = pure Japanese prose, no code fences.`
  return agent(prompt, { label: id, phase: 'Compress', schema: SCHEMA })
    .then((r) => (r ? { ...r, id } : null))
}))

return results.filter(Boolean)
