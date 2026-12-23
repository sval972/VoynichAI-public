# E056 - Frozen known-answer multiplicity pilot

Prospective protocol after E055 preparation, before any language-feature count or distance. Inputs only E055 selected_blocks and seal. No native text, new source, download, resampling or parameter search. This is an original narrow diagnostic, not a numerical replication of Hauer-Kondrak.

## Fixed panels and acquisition views

Language order for serialization only: Arabic, English, Hebrew, Latin. PRIMARY: AR_LETTERS, EN_LETTERS, HE_FINAL, LA_EXPANDED. FINAL_FOLDED: replace HE_FINAL by HE_FOLDED. ABJAD: AR_LETTERS, EN_ABJAD, HE_FOLDED, LA_ABJAD. LITERAL: PRIMARY with LA_LITERAL. Every panel has exactly one view per language; no minimum/average over candidate variants and no retrospective best-panel selection. Queries originate from the panel's declared source-view acquisition transformation, then inference receives only their anonymous multiplicity histogram. True language labels are used for scoring/removal controls, never choosing an inference branch.

## Features, support and distances

For each whole word, partition its length into descending character multiplicities, e.g. abba→(2,2), abca→(2,1,1). These are invariant to bijective character relabeling and arbitrary within-word permutation. Only exact lengths2,3,4,5,6 enter the feature; retain full length-support counts. For each length, normalize observed partition counts into an empirical probability distribution with no smoothing. Distance is the equally weighted mean of five total-variation distances: D=(1/5)sum_L (1/2)sum_partition |p_query-p_fit|. Exact rational arithmetic; score0..1; exact ties yield no unique prediction and count as incorrect. Save full candidate ranking with tied minima, never lexical tie-break a scientific result.

Candidate fitting pools the frozen10,000 tokens from GEN+EXO. Every length requires>=50 candidate tokens. Each500-token query requires>=5 tokens at every fixed length. Failure at any length makes that query unscorable in its panel; a candidate support failure makes the entire panel unscorable. Never drop a failed length, renormalize selected lengths, or lower floors. Preserve failures and count them in the denominator of full-pilot gates.

## Calibration and frozen evaluation

LEV supplies16 calibration queries per panel (four per language). NUM/DEU supply32 evaluation queries per panel. Compute closed-set ranks, then an absent-language run removing exactly the true candidate, with no refitting. A single distance acceptance threshold per panel may be calibrated only if all16 calibration queries are scorable, have uniquely correct closed-set predictions, and max(closed-set nearest distance) < min(absent-language nearest distance). If so, threshold is their exact midpoint; accept a unique nearest prediction only when D<=threshold. Otherwise threshold is unavailable and every query is unaccepted. This stringent gate is a pilot readiness rule, not a significance test or universal target.

Evaluate the saved threshold once on the32 later queries. Report coverage, unique correct ranks, accepted correct/wrong/unknown counts, and false acceptance after true-candidate removal. A panel passes the full readiness gate only if calibration succeeds, all32 evaluation queries are scorable, all32 uniquely correct closed-set matches are accepted and no absent-language query is accepted. Failure is informative and blocks native language interpretation; do not retune using evaluation outcomes. Provide confusion counts and per-language/book summaries without confidence intervals treating blocks as independent.

For every query/view and candidate/view, verify feature invariance under word reversal, sorting characters within each word, and a fixed deterministic bijection of distinct characters to private-use codepoints. These manipulations retain multiplicity exactly; successful ranking cannot establish word order, grammar, semantics or decipherment. This is a structural identifiability limit even if statistical gates pass.

## Predictions and verification

Expect some known-language information but no claim in advance that all four sources or panels separate. Final-form/abjad/ligature views may change ranks; report all panels. Expect exact invariance controls by construction, independently checked. Predictions are qualitative, not tuning targets.

Use scientific tests with hand-computed partitions, distances, disjoint supports, ties, support floors, strict calibration separation, equality failure and unknown-label inference. Independent verification must reconstruct counts via pairwise character-equality groups (not Counter fingerprint helper), distances and all decisions; no true label passed into inference. Verify all prior seals and immutable registration. Save candidate/query features and every distance, support failure and calibration decision. Local CPU expected under1minute, <=20MB outputs, no GPU/Azure; no long unattended job.
