# E697 — Prospective bounded unanchored known-source literal-key control

E696 qualifies a bounded heuristic, not a complete decoder. Test a new fixed
control with no supplied letter mappings. Do not retry E695 ALL, reopen earlier
grids, change priors/temperature or adapt budgets after results.

Use unchanged E695 frozen M2 trained on the first20000 medical WORDs in24-word
blocks, alphabet36. Freeze two new seed697 codebooks, one per window start,
before parsing selected probe values. New starts60000/80000, lengths24/240WORDs
each (nested first24 versus first240). Same codebook within a start; queries
receive no state from each other. Raw bytes/cuts retained. Allsourcealready
exposed DEVELOPMENT; notblind. If unseencharacter, retainNOT_READY with no
alphabet expansion, replacement or shortened passage.

Encode one opaque literal unit per source letter, noNULL/COPY. Supply only units,
the full DESIGN alphabet and frozen M2. There are NO oraclekeyanchors; the known
alphabet/language/model remain strong supplied assumptions, not languageID.
No dictionary, words, source boundaries, teacherkey or encoderseed enters search.

Fourqueries orderstart60000length24/240 then80000length24/240. Use frozen E696
search with8restarts×10000steps, temperature5→0.05, declared1e-10zero policy,
frequencyinitial firstrestart/randomothers. Optimizerseed697000+queryordinal,
separate from private encoderseed. Persist completequerycompressed JSON with
all320000total proposals/traces, retainedcandidatekeys/texts/exactscores, best
retainedties and drift. No earlystop ontruth or modelscore, no additionalrestarts.

CPUexpected1–5minutes; phase600s,256MiB output, stopmarker
cache/E697_STOP_AFTER_CURRENT_QUERY, checksbetweenqueries. Save each completed
query; phasecensor/unprocessed retained, noautoresume/capraise. Notifybefore run.
Freezepredictionoutputs before truth evaluation. Globaloptimality/uniqueness
remainUNPROVEN even when the teacher is recovered.

Evaluate all retainedcandidates and bestretained classes versus truth. Report
exact observed-map/text recovery, correct observedmapping counts, positionwise
character matches (same-length fixedcipherposition, notedit-distanceCER), full
teacherexactscore and bestretainedexactscore. Classify:
TRUE_BEST_RETAINED if all bestretainedtextclasses equalteacher;
PRIOR_MISSELECTS_WITNESS if some wrong bestcandidate has score>teacher;
PRIOR_TIE_WITNESS if a wrong bestcandidate equals teacher score;
SEARCH_INSUFFICIENT if bestretainedscore<teacher.
These are diagnostic evidence, not globaloptimum proofs. No successrate predicted.
Long/short pairs differ in observed units and sourcecontent; not causal sample
size proof. No word-division/meaning/physicalglyph/languageclaim.

Independently reconstruct selectedwords/rawbytes/codebooks/roundtrip from E651,
verify frozenmodel/alphabet provenance, every retainedkey/injectivity/text/exact
score, exact teachercomparisons and all evaluations. Independently replay every
savedproposal with direct full-text log scoring (no producer factor imports);
if numerical/decisionmismatch retain and markunconfirmed, no silent tolerance
change. This secondpass maytake severalminutes; notifyduration/caps/checkpoints.
No model/character/view/dictionary tuning basedonoutcomes. Fixedtransfergrid
closes afterreport, preserving allerrors/negative results and originalstates.
Plain-language report/state/localcommit. No native/protected/newsource/image/
GPU/Azure/install/contact/publication/reset. STOP physicalDisk154/NTFS140.
