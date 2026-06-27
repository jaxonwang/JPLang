export const meta = {
  name: 'jlpt-coverage-review',
  description: 'Independently review each JLPT level: confirm union of articles covers all grammar+vocab, each article is a <5-min read, and words are embedded in sentences (no lists)',
  phases: [
    { title: 'Review', detail: 'one reviewer per level audits coverage + constraints' },
    { title: 'Verify', detail: 'adversarial re-check of any reported gaps' },
  ],
}

// args: { levels: ["N5",...] }
const levels = args.levels

const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    level: { type: 'string' },
    vocab_all_covered: { type: 'boolean' },
    grammar_all_covered: { type: 'boolean' },
    vocab_missing: { type: 'array', items: { type: 'string' }, description: 'assigned words whose surface AND reading are both absent from the combined article bodies' },
    grammar_missing: { type: 'array', items: { type: 'string' }, description: 'assigned grammar patterns whose Japanese core fragments are all absent' },
    length_violations: { type: 'array', items: { type: 'string' }, description: 'article ids whose body exceeds a <5-min read (~2000 jp chars)' },
    list_violations: { type: 'array', items: { type: 'string' }, description: 'article ids that use word-lists / 【】 headers / comma-dumps instead of sentences' },
    readability_notes: { type: 'string', description: 'brief qualitative note on whether the articles read as natural prose' },
  },
  required: ['level', 'vocab_all_covered', 'grammar_all_covered', 'vocab_missing', 'grammar_missing', 'length_violations', 'list_violations'],
}

phase('Review')

const results = await parallel(levels.map((lv) => () => {
  const prompt = `You are an independent JLPT ${lv} coverage reviewer. Audit the generated articles for this level.

Do this by reading files yourself:
1. Read reference/manifest.json -> ["${lv}"].articles : the list of article ids and the exact vocab ([surface,reading]) and grammar ({pattern,cores}) assigned to each.
2. Read each articles/<id>.md for this level (ids look like ${lv}-01, ${lv}-02, ...). The Japanese body is inside the \`\`\`japanese fence.
3. You may also run the deterministic checkers and read their output:
   - python3 scripts/verify_level.py ${lv}
   - python3 scripts/verify_article.py ${lv}-01   (etc.)

Determine, for the UNION of all ${lv} articles:
- vocab coverage: every assigned word must have its exact surface OR reading appear as a substring somewhere in the level's combined bodies. List any that do NOT (vocab_missing).
- grammar coverage: every assigned grammar pattern must have at least one of its Japanese core fragments appear. List any missing (grammar_missing).
- length: flag any article whose Japanese body exceeds ~2000 chars (not a <5-min read) -> length_violations (the article id).
- no-lists: flag any article that uses 【】 headers, bullet lists, or long comma-separated word dumps instead of real sentences -> list_violations (the article id).
- readability: briefly judge whether the prose reads naturally.

Be rigorous and literal about substring matching — trust the deterministic checker output where available. Return the structured object.`
  return agent(prompt, { label: `review:${lv}`, phase: 'Review', schema: REVIEW_SCHEMA, agentType: 'Explore' })
}))

return results.filter(Boolean)
