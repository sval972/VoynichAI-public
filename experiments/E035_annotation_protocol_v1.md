# E035: existing raised-comment coverage and saved-score contribution

Frozen 2026-09-21 before annotation counts or contribution outcomes. Motivated by the single already selected E034 f85r1.12 am<!raised> example. No new fit, image review or corpus correction.

## Plain-language explanation

Count where the existing transcriptions mention raised writing, then see how much those lines contribute to the earlier prediction gain. Missing comments do not prove normal writing. We will preserve that distinction and all source differences.

## Scope and literal annotation rule

Read only ZL/IT main-training records from the preserved processed locus corpus. Extract each inline comment matching <! ... > (all characters up to the next >, excluding the surrounding delimiters). A whole locus is flagged if any extracted comment contains the case-insensitive whole word raised. Match boundaries using Python Unicode word-boundary semantics. Thus Raised and 'raised.' match, unraised and 'raisedness' do not. A phrase such as 'not raised' is still a literal mention and must remain explicit; do not infer affirmation, attach a free-text note to a token automatically or classify handwriting from absence of comments. Headers outside locus raw_text are out of scope.

Report total training loci, loci with any inline comment, raised-mention loci and exact matching comments/source offsets for each witness. Save all inline-comment records to preserve nonmatches. No vocabulary expansion to superscript, elevated, abbreviation or other terms after counts. No use of held-out raw_text in parsing or output. The existing processed corpus is read as a stream; filter split/source before inspecting raw_text.

## Saved E032 score audit

Reuse exactly four E032 cohorts x two panels and all five frozen models' saved losses, with no refit. For each of eight configurations, define two prospective flags: SOURCE (matching comments in that source's locus), and WITNESS_UNION (either ZL or IT raw training record for the same locus ID mentions raised). The union is a conservative annotation-availability sensitivity, not evidence that the unannotated source agrees with the note. Do not pool witnesses as independent evidence. Sixteen audit configurations, all retained.

For each flag/configuration: retain original token/character/folio/fold denominators; count marked loci/tokens/characters/affected r-m events; split the saved total BASE-minus-LINE and M2P-minus-LINE bits into marked and unmarked contributions. Preserve signed contributions; their fraction of total can exceed1 or be negative and is not a causal fraction. Zero total -> null fraction.

Omit whole marked loci and recompute equal-physical-folio and character-weighted bits/character for all five models using saved losses. Keep retained/lost folios and fold counts, every fold's gain and any empty fold. Report original score means alongside the sensitivity. Omission changes the evaluation mix without refitting counts, so this is an adaptive descriptive influence check, not a clean-data model, causal attribution, new independent prediction test or annotation-controlled comparison.

No support/power claim from unmarked lines. If coverage is sparse or source-asymmetric, state that a prevalence/causal conclusion is unsupported. Do not alter E032 criteria or models based on this audit. Predefined numerical question: does LINE-minus-BASE improvement remain positive in both strict matched witnesses under the union omission? Report rather than convert that sign into a hypothesis significance level. E031 variable strata are not used.

## Correctness and preservation

Test inline boundaries, mixed case, word boundaries, negated literal mentions, empty/unclosed comments and source filtering; test exact bit decomposition, denominator changes and fully omitted folios/empty folds on synthetic records. Independently reconstruct source comments and every score sum/omission from saved inputs with a separate parser/reducer. Verify all prior seals and input hashes, save every zero/negative case, refuse overwrites. Reports include a plain-language section. Expected CPU under two minutes, under10MB, no GPU/Azure/background job. The known raised exemplar is discovery evidence; no broader annotation outcome was inspected before freezing.
