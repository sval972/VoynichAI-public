# E1490 — Does the spelling profile retain partial layer order at fixed lengths?

5 November 2026, cycle 83 block 4. Prospective derived TRAIN diagnostic.

## Plain-language question

Do generated words arrange the described symbol classes like the manuscript
when every word has its actual length? Compare independent word profiles
(IID) with one shared profile per line tail (PROFILE). An excess of valleys
under both references would identify an ordering failure beyond their existing
length and profile information. The source's missing full grammar remains parked.

## Inputs, independence and exact budgets

One producer and one auditor pass each on E1165's ZL_EVA/IT_EVA TRAIN frames
and E1142 derived metadata, same hashes as E1480. Existing split/fold metadata
may be read. Validate roles, folds, alphabet and exact annotation identity
joins before fitting. Every original eligible line and tail word remains;
hide the first word, supply the remaining count and full length vector.
Fit only the four other physical-group folds, use E1480's group-count prior
and common lower-order/class-specific order-two laws. Query annotations hidden.
New study allowances do not reopen old native phases or result archives.

Source-history identities/manual review are retained in E1487 and the source
exception assessment. No new retrieval/page reading or old source payload.
The newly assessed class description is prior art, not independent evidence;
all source examples, exceptions and pooled frequencies remain quarantined.
No raw transcription, images, VAL, FINAL, provider TEST, external or cloud use.

Six new source passes maximum, 600 seconds per phase, 64 MiB per output plus
16 MiB progress. Frozen files and current committed bytes checked before any
native pass. Reserve started marker exclusively; preserve original failure
and partials; retire unconsumed phase budgets after failure, with no rerun.

## Frozen partial condition and uncertainty

Lex literal EVA words left to right with longest units first:
cth/cph/ckh/cfh, ch/sh, then ee where enabled, then single characters.
Core rank3: t/p/k/f and their four wrapped units. Mantle rank2: ch/sh/ee.
Crust rank1: d/l/r/s/n/x/i/m/g. q/a/o/y and isolated e are neutral.
Residual c/h or any unclassified unit makes the entire word UNKNOWN.
This is a conditional transcription mapping, not established physical units.

Two prespecified mappings: PAIR_E uses ee as rank2 and neutral single e;
IGNORE_E leaves every e neutral. The latter is a segmentation-sensitivity
check, not the source's exact grammar. No best mapping is selected later.

A valley is any i<j<k with rank[j]<min(rank[i],rank[k]); equivalent to a
decrease followed later by an increase after equal adjacent ranks collapse.
Classifiable words with no valley are compatible, including short/empty rank
sequences. Store each word's density sequence, unknown units, status, source
identity and spelling digest, without rewriting the transcription.

For each group record N total words, V definite valleys, U unknown words.
The true violation fraction is conservatively bounded by V/N and (V+U)/N.
All words remain in N. Equal physical-group means define primary bounds.
Secondary opportunity counts require at least three ranks and two distinct
ranks; never replace primary denominators with a favorable subset.

Before generation require original E1480 fitting support and at least 100
classifiable opportunities in 10 groups per mapping/view. A support failure
in either view is UNASSESSABLE_SUPPORT before either native generator runs.

## Proper fixed-length reference sampling

For a component with local row P(c|a,b), define F_0(a,b)=P(EOS|a,b),
F_r(a,b)=sum_c P(c|a,b) F_(r-1)(b,c). Treat START contexts separately.
Length mass Z(L)=sum_c P_initial(c) F_(L-1)(START,c).
Sample first c proportionally to that summand, subsequent emissions
proportionally to P(c|a,b) F_(remaining-1)(b,c). Final EOS is already charged.
Compare masses to reused E1482 forward calculation to relative 1e-10.

IID samples a component independently for each word with weights
pi_z Z_z(L). PROFILE samples one component for the entire tail with weights
pi_z product_i Z_z(L_i), then words conditionally independent at those lengths.
Both are proper conditional laws. No actual spelling/density affects component
selection. The full length vector is supplied information, not predicted.

Generate 39 complete cohorts for each law/view, seed1490000+10000*viewindex
+1000*fold+draw. Use the same per-line profile uniform and per-word 64-bit
seeds for both laws. Preserve all complete cohort hashes, selected components,
IID component uniforms use Random(word_seed XOR 0x1490), independently of the
word's emission stream. PROFILE uses the per-line uniform. Component arrays
are retained as well as hashed.
integer group counts, fitting count digests and progress. No replacement.

## Primary decision, correctness and interpretation

For each mapping/view/law compute equal-group V/N and (V+U)/N for all 39
cohorts, their min/max envelopes and means. A robust deficit requires observed
upper bound below every cohort lower bound AND at least .01 below their mean
lower bound. A robust excess requires observed lower bound above every cohort
upper bound AND at least .01 above their mean upper bound.

If all mappings/views flag the same direction for PROFILE, record
PROFILE_ORDER_MISMATCH (including IID's separate flags). If both observed
bounds lie within the corresponding generated envelopes in every mapping/view,
record NO_ORDER_MISMATCH_BY_THIS_CHECK; otherwise UNRESOLVED. These are
descriptive adequacy decisions, not calibrated family-wide tests/equivalence.
Do not count two related transcriptions as independent confirmation.

Qualify parser on explicit positive/negative/unknown examples, exhaustive rank
strings through length8 against the triple definition, and exact enumeration
of tiny component length/conditional probabilities. Check native forward/back
mass agreement, normalized conditional rows, sampled lengths, independent
producer/auditor lexer and valley calculations, all group/cohort counts/hashes.
Auditor uses independent local probability implementation and aggregation;
numeric agreement tolerance1e-10. Program agreement is no new observation.

No new word grammar, surface probability score, historical inference, language
or meaning follows. A mismatch motivates a separately frozen normalized
constraint model only if uncertainty bounds permit it. A nonmismatch parks
this ordering addition rather than trying strengths, units or thresholds.
