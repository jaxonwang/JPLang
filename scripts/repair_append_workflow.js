export const meta = {
  name: 'jlpt-article-repair-append',
  description: 'Append-only repair: keep existing article body verbatim, add new sentences that embed every still-missing vocab/grammar item',
  phases: [
    { title: 'RepairAppend', detail: 'one agent per article appends sentences for missing items' },
  ],
}

// args: { ids: [...] }
const ids = args.ids

const SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    added_jp: { type: 'string', description: 'NEW Japanese sentences (prose) to append to the existing body, embedding every missing item. Sentences only, no lists, no 【】.' },
    added_zh: { type: 'string', description: 'Simplified-Chinese translation of added_jp only' },
  },
  required: ['id', 'added_jp', 'added_zh'],
}

phase('RepairAppend')

const results = await parallel(ids.map((id) => () => {
  const prompt = `You are doing an APPEND-ONLY repair of JLPT article ${id}.

Read reference/repair_needs.json -> entry "${id}". It lists vocab_missing ([[surface,reading]]) and grammar_missing ([{pattern,cores}]) that are NOT yet in the article. (You may also read articles/${id}.md to see the existing topic/tone, but you will NOT rewrite it.)

Produce added_jp: a few NEW natural Japanese sentences (a short continuation paragraph) that, together, embed:
- every missing vocab word — its EXACT written surface OR EXACT reading must appear as a substring (prefer the written surface verbatim from the list), used in a real sentence;
- at least one Japanese "core" fragment of every missing grammar pattern, used grammatically.

CRITICAL — DICTIONARY FORM: the substring check is literal. Many of these words are likely missing because earlier text used a CONJUGATED form. You MUST include the EXACT surface string from the list. If the missing word is a verb like ぶつかる / 揃える / 描く, write a sentence that contains that exact dictionary form as a substring (e.g. end a clause with the dictionary form: "…机にぶつかることがある。", "道具を揃えるのは大切だ。", "絵を描くのが好きだ。"). Do not only use the て-form or past form. Double-check each missing item appears character-for-character.

CONSTRAINTS:
- added_jp must be natural connected PROSE (sentences ending in 。). NO 【】 headers, NO bullet lists, NO long 、-separated runs of bare nouns. Weave words into clauses with verbs/particles.
- Keep it reasonably tight (ideally under ~900 Japanese chars) since it will be appended to an existing body and the total must stay a <5-minute read (<2000 chars total). The existing body is already short, so you have room, but do not pad.
- It should read as a coherent continuation of the same article topic if possible.

Also produce added_zh: the Simplified-Chinese translation of added_jp.

Return the structured object. Make sure EVERY missing item for ${id} appears in added_jp.`
  return agent(prompt, { label: id, phase: 'RepairAppend', schema: SCHEMA })
    .then((r) => (r ? { ...r, id } : null))
}))

return results.filter(Boolean)
