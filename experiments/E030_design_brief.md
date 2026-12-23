# E030 design brief: positional-form support before decipherment

Created 2026-09-20 after [LR001](../reports/HEBREW_JUNIPER_REVIEW_2026-09-20.md). **Design only: no protocol frozen and no experiment run.** The user explicitly paused experiments for the targeted Ultra literature review. Start protocol preparation and execution only after the user returns to High and resumes research. E029 retains its existing number and sealed brief; its scheduling is deferred, not its evidence altered.

## Plain-language explanation

We want to establish whether some symbols really belong at endings, and what kind of ending matters. A letter that mainly occurs at the end of a line could have a different explanation from one used at the end of every word. The first experiment will inventory these positions and exceptions without changing any letters or trying to read Hebrew. If a stable pattern survives different transcriptions and spacing choices, we can next test a small model in which one letter has alternate written forms. Either outcome will help us choose the next step.

## Research decision and hypotheses

H009 asks whether some distinct surface signs are positional forms of a shared underlying unit. H010 asks whether a particular illustration/name supplies a Semitic juniper anchor. H011 asks whether a bounded Hebrew encoding model explains and predicts the text. These are separate hypotheses. E030 addresses **the distributional prerequisites of H009**, not a phonetic value, plant identity, language ranking, or decipherment.

Do not choose the next experiment by whether it increases Hebrew's apparent plausibility. Its decision value is whether the available sources support a stable, adequately distributed positional phenomenon deserving a more specific model.

## Minimal E030 audit, to preregister before execution

Use the existing sealed training-only view construction and documented EVA/STA conversions. Freeze the exact view list, source hashes, eligibility rules, all unit categories, layout categories, exclusions, and any minimum-support classification before producing a new manuscript table. Do not silently turn a design brief into a frozen protocol. Read code/metadata to resolve extraction semantics first; do not inspect holdout text.

For every unit, retain:

- Total occurrences and occurrences at word end, with both P(word-final | unit) and P(unit | word-final); denominators and zero/undefined cells must be explicit.
- Initial, interior, final, and singleton roles. Single-unit tokens are both initial and final in ordinary language; use a separate cell to avoid a misleading double count.
- Word positions crossed with line role, distinguishing line-interior from line-final tokens and preserving single-token lines separately. Paragraph role is available/unknown, never inferred from a proposed reading.
- Physical-folio support and distinct-token-type support alongside occurrence counts. A repeated token concentrated on one folio must not look like independent recurrence.
- All exceptions, rare signs, unresolved forms, excluded loci and uncertain boundaries. Zero observed interior cases is an observation with a support limit, not proof of a universal prohibition.
- Witness/spacing/unit sensitivities, including a matched-locus comparison where eligibility changes. Do not attribute a changing sample to a new alphabet. Do not treat witnesses as independent samples.

Predeclare the complete table family rather than selecting striking symbols. The externally proposed EVA r/m pair may receive an explicitly labeled descriptive row; its selection came from public literature, and no /r/ value or merger is accepted. Do not force five candidate pairs.

If thresholds are used for descriptive categories, choose and justify them before inspecting the new table. Preserve raw counts for every category regardless of threshold. The natural labels are **end preference**, **no observed nonfinal instances with stated coverage**, and **insufficient support**. None means established allography. No p-value search or automatic pair ranking is needed for this initial inventory.

Correctness requirements: synthetic boundary fixtures, exact partition/count identities, shared-locus checks, physical grouping verification, independent reconstruction of a small fixed set of cells, and full source/earlier-seal checks. Reuse existing verified parsing/units; do not write tests that merely duplicate new implementation. Save failed runs and a plain-language report.

This should be a small local CPU audit. Measure an implementation estimate before launch; no GPU, package, or Azure resource is currently justified. If the plan expands into a long job, notify the user with time/storage/checkpoint estimates first.

## Decision after E030

| Outcome | Next decision |
| --- | --- |
| Stable positional preference with usable folio/context support | Register a separate candidate-pair and normalized-prediction study; no phonetic assignment yet |
| Mostly line/singleton/spacing effects | Prioritize layout or measurement explanation; preserve word-final hypothesis as unsupported in that scope |
| Sparse or contradictory evidence | Report the limit and return to E029 or another supported mechanism question; do not relax thresholds to rescue a preferred pair |

Even a strong positional association leaves suffixes, abbreviations, boundary signs, and generation rules as alternatives. Pair identity needs independent evidence, not just complementary positions.

## Conditional follow-up A: positional-form models

Select pairs from independent paleographic criteria or a clearly separated development-selection procedure. Register all considered candidates, the selection budget, and failed candidates. Bax r/m remains an externally informed candidate, not independent validation.

A model must generate the original surface strings with normalized probability, including the cost of choosing the visible variant. Compare against the retained raw M2P/EDGE baselines and suitably matched parameter-sharing/context alternatives. A mechanical entropy reduction after collapsing symbols is not the success criterion. Unit conversion must preserve alignment and scoring length; no silent many-to-one loss of the observable.

Separate word-final realization, line-conditioned flourish, suffix, abbreviation, and hand-specific variants. Use supported strata only; the failed E007 hand/section support gate remains binding for its original question. Main-train development folds have been used repeatedly. New scores on them are development evidence, even under a newly frozen protocol. Independent confirmation needs a later documented evaluation and exposure review; it is not automatically granted by five-fold evaluation.

Controls: known positional variants in Hebrew and Greek, Arabic joining shapes with their actual representation, suffix/abbreviation mechanisms, and synthetic known-answer cases. Modern sources can verify measurement code. Historical comparison requires dated witnesses, exact normalization, and explicit preserved versus collapsed allographs. Do not compare visible EVA signs to Arabic base codepoints as if those were equivalent visual inventories.

## Conditional follow-up B: botanical anchors

Maintain a candidate ledger with image region and source, literal full token, witness alternatives, uncertainty, proposed taxon, alternative taxa, date/region of lexical attestation, language/script, prefix segmentation, vowel policy, reading direction, mapping, and exceptions. LR001 seeds documentary claims only, not verified alignments.

Before scoring, independently assess images without the proposed text reading; allow rejection/abstention and record alternatives. Do not contact researchers without authorization. Obtain historical lexical sources before promoting modern name matches to medieval evidence. Freeze a single mapping across anchors and preserve every failure. Include alternative-plant/name and label-reassignment controls under the same search freedom. Reserve entire unused anchors, not alternate spellings of the discovery example. Bax's already public examples cannot serve as fresh confirmation.

## Conditional follow-up C: language-ranking replication

Resolve original input provenance, Currier representation, vowel/pointing rules and Hebrew final-form normalization. The released code alone does not settle upstream preprocessing. If original data cannot be recovered, label a substitute as a robustness experiment rather than exact replication; no open-ended acquisition campaign.

Compare full-character and deliberately folded-final views under frozen rules, with spacing and unit sensitivities. Separate repeated-symbol structure from length distribution. Use multiple appropriate historical sources where feasible; preserve genre/date mismatch rather than conceal it. Include Hebrew, related/script-sharing alternatives, and non-Semitic controls with a reject-all option.

Run the **entire same search** on known non-Hebrew, pseudo-text and randomized inputs. A separately fitted Latin model on Voynich is not the false-positive control for a Hebrew solver. Fix language lists, alphabet choices, mapping/permutation budgets, dictionary sizes, scoring and correction rules before scoring. Test coherent contextual predictions as well as vocabulary matches; shuffled word order and ambiguous bags are relevant controls.

H011 must distinguish exact global sorting, a fixed noisy-sorting mechanism, and arbitrary within-word anagrams. Specify direction and whether positional forms appear before or after scrambling. A ranking or a bag of valid dictionary words is insufficient for acceptance. A fixed mapping must generalize without per-word repairs, and final linguistic validation needs independent historical-language expertise.

## Checkpoint and preservation

Keep E001–E028, all original source bytes, E029's brief, and the frozen main split unchanged. Public literature exposure is in LR001_public_exposure.json. This design introduces no new main validation/test access. Before any future confirmation, declare the evaluable material and public exposure; do not retrospectively reassign split membership to improve results.

**Next authorized action after return to High:** freeze the bounded E030 positional-support protocol, then execute and independently verify it. Broader modeling and semantic tests remain conditional on that result and their source gates. Current status: documentary review complete, experiments paused, no active computation.
