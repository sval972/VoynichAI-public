# What controlled recovery can—and cannot—establish for Voynich decipherment

Internal methods addendum, v0.14. Unsubmitted and unpublished. This is a retrospective synthesis of completed controls, not a decipherment announcement. No manuscript language, sounds, meanings or actual key have been established.

## Abstract

We test whether missing word divisions and unknown substitution keys can be handled without confusing a plausible output with a correct reading. Exact finite controls separate key ambiguity, word-division ambiguity, search failure and language-score error. A constructed known-language control yields an exact unanchored recovery; other controls produce almost correct keys whose remaining mistakes are preferred by the language score. A prospective comparison does not establish an advantage for the space-aware search. Frozen-key prediction reproduces both successes and mistakes on later source material, while forced completion can turn an honest abstention into a confident error. These outcomes qualify tools and identify failure mechanisms. They do not establish that Voynich uses the tested encoding family.

The empirical claim ledger and earlier editions remain available. This addendum adds selected, source-bound claims rather than re-auditing the entire historical archive. Previous synthesis, claim table, new ledger.

## Research question and scope

A useful decipherment method must predict text that did not determine its key. It must also distinguish failure to find a good key from a model that rewards a wrong answer. We therefore proceed from enumerable artificial cases to constructed ciphers of an existing medical text. This source is designer-exposed DEVELOPMENT material, not new blind validation. Its known Arabic language and supplied character inventory are experimental assumptions; their use is not evidence for an Arabic Voynich reading. The cipher family is also supplied. No new native manuscript, protected validation or final-test text enters these controls.

The earlier Copiale supplied-key study, native transcription uncertainty, word-power constraints and image-readiness limitations retain their earlier scopes. In particular, a caption-derived relation is not independent key discovery, incomplete source coverage is not a language exclusion, and reading a source's bytes to verify its checksum is distinct from parsing its answer labels for inference. The integrity-role clarification records the latter distinction without rewriting earlier receipts.

## Exact common-key inference and unknown divisions

The finite solver assigns one action to each observed opaque unit, consistently across the complete stream. Depending on the registered condition, actions emit a literal, emit nothing, or copy the preceding emitted character. Candidate plaintext belongs to W+, the concatenation of words from a fixed finite vocabulary. Word boundaries need not coincide with apparent cipher gaps. The solver reports all compatible observed maps when enumeration completes, distinct resulting strings and legal cut witnesses. A node limit leaves an unresolved frontier, even if a map has already been found.

Qualification covers {{JOINT_CASES}} questions and {{JOINT_FULL_MAPS}} independent full assignments. In {{JOINT_MANY_KEYS_ONE_TEXT}} cases a unique projected string accompanies multiple keys; string and key uniqueness are different. The {{JOINT_CENSORS}} intentional censors remain unresolved. A deliberately wrong dictionary can yield a unique wrong key. These examples demonstrate the conditional nature of exact inference, rather than its ability to identify the true source model.

The constructed transfer has {{ASSISTED_QUERIES}} conditions, of which {{ASSISTED_CENSORS}} hit the node cap. The solver retains the teacher map in {{ASSISTED_FOUND}} conditions and uniquely identifies it in {{ASSISTED_UNIQUE}}. These totals include fully supplied literal-key roundtrips and strongly anchored partial keys. They are not unanchored recovery rates. The smaller design vocabulary cannot express the teacher streams; the full-work vocabulary can, but is an oracle coverage condition. Even the two correct letter streams admit {{SEGMENTATIONS_FIRST}} and {{SEGMENTATIONS_SECOND}} word divisions. Recovering letters does not identify the original spaces. Transfer report.

## Statistical preference without a hard dictionary

The count models use fixed smoothing and the first source segment. A unigram model scores individual letters; the context model uses short character histories. Exact enumeration of strongly anchored partial keys evaluates {{PARTIAL_MAPS}} maps and {{PARTIAL_SCORES}} model scores. The context model uniquely prefers the teacher in {{PARTIAL_CONTEXT_TRUE}} withheld-letter conditions; the unigram model does so in {{PARTIAL_UNIGRAM_TRUE}}. Most mappings are supplied in these conditions. The entirely hidden exact spaces are explicitly not run because their enumeration exceeds the registered budget.

Unanchored heuristic search removes supplied key entries but retains the known language, alphabet and literal bijection. Of {{FIRST_UNANCHORED_QUERIES}} fixed controls, {{FIRST_UNANCHORED_EXACT}} has the correct best retained key: {{RECOVERED_UNITS}} observed units and {{RECOVERED_LETTERS}} emitted letters are recovered exactly. This is a real controlled capability under those assumptions. It is not a global-optimality certificate or a historical decipherment. The other long control has {{NEAR_FIRST_CORRECT}} correct positions out of {{NEAR_FIRST_TOTAL}}, with a wrong letter strictly preferred to truth. Short controls expose both insufficient search and adverse statistical preference. No restart, alphabet or model rescue is applied to the closed grid. Unanchored report.

## Summing over possible word divisions

For a fixed emitted non-space string x, define

F(x) = sum of P_LM(s) over distinct admissible spaced strings s whose space deletion equals x.

Admissibility permits an optional single space between adjacent letters and excludes leading, trailing and repeated spaces and unsupported characters. Thus F is the probability mass of a restricted observation event. It is not a sum over arbitrary duplicate computation paths, the score of the best spacing alone, or a calibrated probability that the reading is true. One can send inadmissible language-model strings to a reject event. Conditioning on admissibility and fixed observed length adds a common normalizer within a fixed-length key query. Raw scores from different models are not compared as accuracy or evidential superiority.

The soft-boundary calculation agrees with exhaustive enumeration on {{SPACE_CASES}} finite questions and {{SPACE_RENDERINGS}} spaced renderings. Exact arithmetic supplies finite reference results. Conservative scaled integer arithmetic qualifies {{INTERVAL_BOUNDS}} bounds; {{INTERVAL_STRICT}} strict ordering certificates are correct, while {{INTERVAL_UNRESOLVED}} overlapping comparisons remain unresolved. An overlap is not an equality certificate. Large rational calculations and numerical intervals concern arithmetic correctness, not semantic accuracy.

Earlier implementations and failures remain preserved. The first implementation ordered tied cut witnesses incorrectly; its successor repaired that ordering but failed the original long-string logarithmic tolerance, while its runner mistakenly checked a looser tolerance. The final version restores the original tolerance through normalized state calculations. A code-timing statement and older physical truth-file-open flags also have explicit additive clarifications. These are corrections to the record, not erased failures. Arithmetic qualification, interval qualification.

## Local preference versus prospective search

Teacher-neighborhood diagnostics compare {{LOCAL_CANDIDATES}} distinct candidate texts under {{LOCAL_SCORES}} model scores. On the long controls, the space-aware teacher is a strict local maximum in {{LOCAL_SPACE_MAX}} conditions, versus {{LOCAL_BASE_MAX}} for the continuous model. Across the complete grid there are still {{LOCAL_SPACE_WRONG}} space-aware wrong neighbors above truth, versus {{LOCAL_BASE_WRONG}} continuous-model witnesses. A local maximum is neither a global certificate nor evidence that unanchored search can find it.

The space-aware heuristic is separately checked on {{HEURISTIC_CASES}} exhaustively solvable finite cases. It reaches a model optimum in {{HEURISTIC_OPTIMA}} and misses in {{HEURISTIC_MISSES}}. These are optimization outcomes on constructed cases, not manuscript reading accuracies. Floating calculations guide proposals; conservative intervals retain unresolved candidate order rather than claiming false ties or uniqueness.

The prospective comparison fixes equal search budgets, identical initial keys and matched random proposal streams for the continuous and space-aware models. All {{PAIRED_PROPOSALS}} proposals are independently replayed. There are {{PAIRED_EXACT}} queries whose possible-best retained keys are all true, and {{PAIRED_TEACHER_FOUND}} retains the teacher at some point. In the first window, the continuous and space-aware outputs recover {{PAIRED_POOR_BASE}} and {{PAIRED_POOR_SPACE}} positions respectively out of {{PAIRED_POOR_TOTAL}}. Both searches remain below the teacher score. In the other window both recover {{PAIRED_NEAR_CORRECT}} out of {{PAIRED_NEAR_TOTAL}} positions, but prefer the same incorrect letter. One search finds truth and then prefers the mistake. The result establishes neither an overall space-aware improvement nor a need for more search in every failure. Paired report.

## Separating letter recovery, word division and future prediction

With correct letters supplied as oracle input, the best-spacing model finds {{CUT_TP}} internal reference cuts, adds {{CUT_FP}} incorrect cuts and misses {{CUT_FN}}. The exact boundary F1 is {{CUT_F1_NUM}} divided by {{CUT_F1_DEN}}. It recovers {{CUT_SPANS}} exact reference word spans out of {{CUT_REFERENCE_WORDS}}, versus {{PERIODIC_SPANS}} for a fixed-period baseline. These are source-offset span matches, not semantic word translations. The teacher's original cut rendering is a model maximum in {{CUT_TEACHER_MAX}} windows. This conditional result cannot be multiplied by letter accuracy to manufacture end-to-end accuracy. Word-division report.

Future prediction freezes every learned key set before reading later source values. No retraining, key selection or language-model search uses those future plaintext labels. In observed-only mode the good learned key emits {{FUTURE_CORRECT}} correct positions out of {{FUTURE_TOTAL}}, makes {{FUTURE_WRONG}} wrong emission and leaves {{FUTURE_ABSTAIN}} unseen-unit abstention. It completely emits the correct letters of {{FUTURE_WORDS_CORRECT}} out of {{FUTURE_WORDS_TOTAL}} reference WORD occurrences. Their boundaries are supplied for evaluation, not predicted. The weaker continuous and space-aware maps yield only {{FUTURE_POOR_BASE}} and {{FUTURE_POOR_SPACE}} correct future emissions. All discovered keys are retained in reporting.

Conditional completion assigns the sole remaining unused letter to the sole new unit only under the supplied complete-alphabet bijection assumption. For the good map this raises wrong emissions to {{FUTURE_FORCED_WRONG}} and adds no correct letter. Across {{FUTURE_QUERIES}} dependent conditions there are {{FORCED_POSITION_INSTANCES}} forced-position instances: {{FORCED_CORRECT_INSTANCES}} correct and {{FORCED_WRONG_INSTANCES}} wrong. The two good model keys are identical; their duplicated error is one physical source occurrence, not independent replication. Entirely correct future streams number {{FUTURE_WHOLE_EXACT}}. This is a direct warning that a logically unique completion under a mistaken partial key can be wrong. Future-transfer report.

## Interpretation, alternatives and next research decision

The observations support a hierarchy of claims: compatibility with assumptions, preference under a score, recovery against known truth, and prediction on unused source material. None implies the next automatically. The successful constructed key shows that complete key recovery is achievable in a deliberately simplified setting. The wrong high-scoring keys show why plausible language statistics alone are inadequate evidence for a historical reading.

Existing primary-method reviews already document exact optimization, beam search, alternating key/lexicon methods and weighted finite-state calculations. We claim no novelty for these generic approaches. Their reviewed scope and finite-state context are unchanged; no new literature search or replication is represented here.

Stronger search could address demonstrated search insufficiency, but cannot correct a score that ranks the wrong key above truth. Larger language models might improve contextual discrimination, but would require fresh prospective controls and would not establish the manuscript's language or encoding. Hard dictionaries remain useful conditional constraints but can reject genuine unfamiliar words or manufacture a wrong unique reading. Image-assisted names are promising only when the picture-to-text relation and documentary identification are independently supported. Visual resemblance, a suggestive plant name or a language's final letter forms remain hypotheses rather than secure cribs.

The next priority is a bounded readiness check for independently documented image/caption anchors in a known manuscript. Obtain documentary entry-level truth before inspecting new pixels or proposing readings. A successful known-source control could qualify an anchor workflow; a failure should close that candidate rather than prompt new crops or speculative identifications. Direct application to Voynich would still require a separately registered training-only test, alternative assignments and unused corroboration. Closed grids, view budgets, raw source versions and protected splits remain unchanged.

## Plain-language explanation

**Question.** Can we tell whether a proposed reading is actually correct, rather than just looking convincing to a computer?

**Approach.** We hide readable text behind keys that we create, then ask the software to recover the letters and spaces. Because we know the original, we can check every answer. Some tests supply many clues; others hide the entire key. We also freeze a learned key and try it on later text without fixing it.

**Findings.** The software can recover a whole hidden key in one controlled case. Another learned key reads almost all later letters correctly. However, the scoring system sometimes likes an incorrect letter more than the real one. Even correct letters do not guarantee correct spaces. Forcing an unknown letter into the last available slot can create an additional mistake.

**Limitations.** We supplied the source language, available letters and type of cipher. We do not know those things for Voynich. These results improve the tools and tell us which mistakes to guard against; they have not revealed the manuscript's actual words or meanings. A successful artificial example is a useful prerequisite, not a measure of how much of Voynich is deciphered.

**Next step.** Seek evidence that connects a specific image and its caption to independently known text. Such evidence could constrain meanings beyond what letter statistics can do. First qualify that method on a known source, and preserve uncertainty when the evidence is insufficient.

## Reproducibility and publication status

The registered synthesis protocol, frozen selector ledger and claim table bind the displayed empirical counts to completed result files. Prior claim definitions and their original source hashes are retained exactly. The current audit checks selected new sources, inherited-definition identity, arithmetic relationships, displays and local links. It is an independent internal checker implementation, not an independent researcher or external replication, and does not freshly audit every historical source byte.

All experiments remain locally retained with negative outcomes, node censors, numerical failures and additive corrections. This edition is unsubmitted and unpublished. Novelty, external scholarly review, source redistribution rights and human authorship/responsibility remain unresolved. No researcher has been contacted and no paper has been published by this work.
