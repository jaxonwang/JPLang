# Data Sources (all collected from the internet, none hand-invented)

| Dataset | Repo / URL | License | Used for |
|---|---|---|---|
| JLPT grammar (595 points, leveled) | [jkindrix/japanese-language-data](https://github.com/jkindrix/japanese-language-data) `data/grammar/grammar.json` | CC-BY-SA 4.0 | Grammar lists N5–N1 |
| JLPT vocabulary (kanji+reading, leveled) | [Bluskyo/JLPT_Vocabulary](https://github.com/Bluskyo/JLPT_Vocabulary) (converted from tanos.co.uk) | per repo | Vocab lists N5–N1 |
| Japanese word frequency (OpenSubtitles 2018) | [hermitdave/FrequencyWords](https://github.com/hermitdave/FrequencyWords) `content/2018/ja/ja_full.txt` | MIT | Selecting N1 *core* words |

## Counts (verified after download)
- Grammar: N5=77, N4=89, N3=130, N2=149, N1=150  (total 595)
- Vocab:   N5=700, N4=649, N3=1835, N2=1846, N1=3475
- Frequency entries: 34,504
- N1 core selected: top 500 N1 words by corpus frequency, excluding any word already taught at N5–N2 and matching on written surface (not reading).

## Note on the frequency corpus
OpenSubtitles skews toward conversational/drama register, so N1 "core" leans toward
high-frequency spoken words (incl. crime-drama vocabulary). This is a documented,
reproducible signal, used only to rank which N1 words are most worth covering.

## Data-quality corrections applied
- `n3_vocab.csv` had one corrupt row `発生）,発生）` (a stray full-width paren leaked from the
  tanos→CSV conversion). Corrected in place to `発生,はっせい`. A handful of other rows carry a
  part-of-speech annotation in the reading column (e.g. `うん,（感）`, `はい,（感）`); the real word is
  in the surface column, so these match correctly and were left as-is.
- `n4_vocab.csv` had one row with a malformed surface `楽む,たのしむ` — the verb たのしむ is always
  written 楽しむ (the okurigana し is obligatory); `楽む` is a spelling no native uses. Corrected in
  place to `楽しむ,たのしむ` (reading unchanged, so coverage counts are unaffected) and propagated to
  `manifest.json` / `assignments.json`. This differs from valid older okurigana variants the lists
  do keep (e.g. `落す`, `起す`, `集る`), which are real, attestable surface forms and were left as-is.
- `n2_vocab.csv` had one fully corrupt row `あひら,あひら` (both surface and reading the non-word
  `あひら`, misplaced alphabetically between あたりまえ and あちらこちら). The intended word is あひる
  (家鴨, "duck"). Corrected in place to `あひる,あひる` and propagated to `manifest.json` /
  `assignments.json`; the one article using it (N2-01) was updated to あひる.
- After de-duplicating exact duplicate rows, the effective covered counts are N5=697 and N2=1844
  (others unchanged).
