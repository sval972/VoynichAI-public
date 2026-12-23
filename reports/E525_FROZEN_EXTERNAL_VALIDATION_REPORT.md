# E525 — Frozen external validation supports a narrow context benefit

Both preregistered predictions pass under the unchanged small E522 model. Five-character context predicts the eligible validation text better than unigram frequency, and the supplied original reading ranks strictly first in all eight fixed equal-length letter-swap controls. This validates a limited method task; it is not a Voynich translation, language identification or unrestricted key recovery.

Selection, model, parser, representation, features, eligibility rules, evaluation code and hypotheses were frozen before acquiring any selected PRIOR_VAL bodies. The first eight literal-path-sorted validation folders were used; within each, the first filename-sorted chapter was retained, without fallback. Sixteen public requests yield 2,283,443 raw bytes, all immutable-commit/Git-blob/SHA256 verified. Creator source: Oliver Hellwig, DCS, pinned commit 8aeed5a1343d0e48b64eb32af8c00e8c6eb29359, source-child documentation CC BY 4.0 as scoped in E509. Exact source URLs, terms provenance and receipts remain preserved locally.

Of 613 predefined prefix content blocks, 570 pass the unchanged structural/layer/conversion gates. The derived view joins accepted FORM words with one ASCII space, without normalization, repair or cross-block concatenation. Refused blocks consume the prefix budget and are not replaced. Full original bodies and separate layers remain preserved; the original source is not claimed to use this orthography.

The original readings contain 41,908 predicted events, including segment ENDs, with ten UNK-category occurrences. Mean natural-log scores per event are −3.37010 at unigram, −2.73246 at context two and −2.90601 at context five. Context five improves on unigram by 0.46409 log units per event, but context two predicts better than context five. The model/order is not changed in this experiment in response to that result. These likelihoods refer to a finite character/UNK view, not exact arbitrary-Unicode probabilities or semantic accuracy.

Each case includes 64 fixed letter swaps, all preserving length, spaces and boundaries; length-only ties all 65 readings. The original truth is explicitly supplied. The per-case results are:

| Case | Source title label | Admitted / fixed prefix | Actual rank, unigram | Actual rank, context 2 | Actual rank, context 5 | Context 5 actual minus best wrong, log units |
|---|---|---:|---:|---:|---:|---:|
| 0 | Abhinavacintāmaṇi | 84 / 100 | 3 | 1 | 1 | 87.1404 |
| 1 | Avadānaśataka | 69 / 69 | 5 | 1 | 1 | 154.3448 |
| 2 | Baudhāyanagṛhyasūtra | 37 / 38 | 10 | 1 | 1 | 14.9144 |
| 3 | Bhallaṭaśataka | 88 / 100 | 8 | 1 | 1 | 47.3076 |
| 4 | Buddhacarita | 95 / 100 | 3 | 1 | 1 | 9.2271 |
| 5 | Daśakumāracarita | 98 / 100 | 6 | 1 | 1 | 202.8732 |
| 6 | Haribhaktivilāsa | 93 / 100 | 7 | 1 | 1 | 25.4812 |
| 7 | Kauṣītakagṛhyasūtra | 6 / 6 | 8 | 1 | 1 | 0.0082 |

There are 512 constructed wrong trial mappings, not 512 independent sources. Case seven has only six segments and a context-five winning margin of about 0.008 log units: a narrowly correct rank, not strong confidence. Title-prefix role coupling does not establish independent textual provenance. Swaps can produce dictionary-invalid words; these are weaker confusers than the near-correct dictionary-compatible keys that defeated E522. This result neither repairs nor supersedes that failure. No native cipher family follows from Sanskrit controls.

Removing truth leaves only wrong raw-argmax choices; calibrated abstention is still unavailable. Predictive structure and a high score cannot establish answer presence, grammar, meaning or a true key. Punctuation parity remains unestablished for the separate older reference control; no colon/visarga substitution has been introduced.

Sixty source-free fixtures pass before acquisition. The independent audit verifies fixed folder/file selection, raw/Git hashes, source and prefix preservation, coverage decisions, pair selection, literal swaps, all 111,150 per-segment scores and aggregate rankings with separate probability arithmetic. The previously qualified parser and conversion primitive are shared, not independent linguistic confirmation. All three disk guards are clean; acquisition/evaluation/audit finish in about 9/24/23 guarded seconds. No GPU, Azure, researcher contact, publication, model refitting or validation tuning occurred.

Exposure is explicitly recorded: these eight PRIOR_VAL folders are now exposed under a documented frozen evaluation, with whole-body structural parsing and bounded prefix conversion/scoring. The other 27 PRIOR_VAL folders, all 39 PRIOR_FINAL folders, native protected text and old reference CAL/FINAL remain unopened. Original role ledgers remain immutable historical records; the new exposure log qualifies their earlier values-unexposed status.

Next preserve this small prior as a qualified structural baseline. Harder dictionary-compatible key selection, calibrated rejection of wrong candidate lists, physical glyph/word segmentation and independent picture/text constraints remain open. A larger model is a possible future intervention requiring its own rationale and controls, not an automatic conclusion from these results.

## Plain-language explanation

**Question.** Does the context benefit survive on external text we had not opened before freezing the test?

**Approach.** We locked the model and rules, received eight preselected chapters, kept uncertain sentences out without replacing them, and compared the unchanged reading with equal-length letter swaps.

**Findings.** Context predicts the new text better than letter frequency alone and selects the original in all eight control sets. One set wins by a very small margin. Using more context does not always improve prediction.

**Limitations.** These altered readings can contain unfamiliar words, so they are easier than almost-correct readings made of dictionary words. The latter test still fails. Correct rank among supplied answers does not show that we can discover the real Voynich key or recognize when every answer is wrong.

**Next step.** Keep this validated baseline, address the harder ambiguity/rejection problem, and seek independent constraints from the manuscript's writing and illustrations.
