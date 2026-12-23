# E1125 — Does full-line advantage survive common selection normalization?

31October2026. Cycle5block4, prospective before new normalization code/native
event probabilities. E1124complete sealed; all prior comparisons remain closed.

## Question, evidence and explicit rivals

The original derived TRAIN population contains eligible lines with≥3words. E1124
assigned complete-line probability under two proper laws defined on ALL nonempty
valid spaced lines. Those primary scores are valid full probabilities; they also
charge how much mass a model puts outside the selected population. That distinction
matters before interpreting its winner as the better within-population generator.

Compare the EXACT same frozen CONT and RESET laws conditional on E={at least two
SPACE events, i.e.≥3words}. No observed word count/length/glyphs/first word supplied
to this primary law, only the shared preexisting eligibility threshold. If the
full-line gain chiefly reflects selection mass, the conditional gain should
shrink. If CONT predicts the within-population lines better, it should remain.
This tests a mathematical production explanation, not language or historical truth.
At most three candidate questions reviewed in20261031_CYCLE5_NEXT_DECISION.md.

Only E1124sealed model/score records and E1122derivedTRAIN identities/masks, all
2257lines,43ZL/45ITgroups, originalfivefolds/separateEVAwitnesses. No E030/raw
source, images, VAL/FINAL/providerTEST or closed source reopening. E1124count
snapshots are reconstructed into qualified row arithmetic, not refitted or tuned.
Verify every target has≥3words; otherwise retain a support failure, no dropping.

## Exact selection laws and prospective algorithm

RESET has geometric wordcount rho from E1122; P(E)=(1-rho)^2 exactly. The
conditional complete-line probability is originalP(line)/P(E) for eligible lines.

CONT uses unchanged first glyph/valid-space/EOS support and stopped order2rows.
Build finite contexts after a glyph: (a,b), b any25EVA glyphs, a=START,SPACE or
any25glyphs. No SPACE after SPACE, so a SPACE event is always followed by a glyph.
Q maps each context to(b,u) by emitting glyphu without a space. s is its SPACE
probability. R maps a context to(SPACE,u) by SPACE then a glyph via the original
restricted post-SPACE row. EOS absorbs failure before the required event.

h1=s+Qh1 is probability of another SPACE before stopping. h2=Rh1+Qh2 is
probability of TWO more SPACE events before stopping. P(E)=sum(first[u]*
h2[(START,u)]). Once the secondSPACE occurs, forced nextglyph and almost-sure
eventualEOS give a valid≥3word line, not a trailingSPACE. Qualified positiveEOS
bound ensures the transient inverse exists. Use one dense solve of I-Q against
s and the25nonzero columns of R; derive h2 from those columns and h1atSPACE,u.
Fixed NumPy double arithmetic; no parameter/context/alphabet search or truncation.
Save states, h1/h2, event masses, dimensions and equation residuals per fold.

Independent audit uses qualified independent rational row equations and a
different forward absorbing recursion with SPACEcounts0/1; the secondSPACE is
success and EOS failure. Propagate probability over rendered contexts until
remaining active mass≤1e-13, maximum100000steps/phase900seconds. This supplies
a rigorous mathematical tail bracket [accumulated success, success+active],
subject to float rounding checked by mass conservation≤1e-11. Require dense
probability within1e-11of that bracket, lognormalizer/line/group scores≤1e-9;
do not increase tolerances or drop contexts after native. All event masses0<p<1.

Qualification: source-free exact rational small-state linear solution vs dense
and independent absorbing recursion; first/SPACE/EOS normalization, geometric
event identity, row snapshot reconstruction, finite-prefix conservation and
selection-support refusal. Score formula signs, equal-group weighting/paired
conservation and symmetric threshold test, source/fold isolation. Reuse E1124
and old probability instruments; no external installed solver/verifierstack.

## Frozen native outcomes and decomposition

For each observed eligible line, conditional bits_m=old full bits_m+log2P_m(E).
CONTgain_cond=oldCONTgain_full+[log2P_RESET(E)-log2P_CONT(E)]. This equality must
hold perline/group/pooled/draw. Save unchanged full gain, selection correction,
conditional gain with the same peroriginalglyph denominator. Original folds,
equalphysicalgroup averaging and2000paired whole-group draws/view, seed1125.
No refit or population-confidence interpretation; adaptive TRAIN and overlapping
witnesses remain. No targetcounts/glyphconditioning in the adjusted primary law.

CONT_RETAINS_ELIGIBLE_ADVANTAGE if conditional equal-group gain>.01bits/glyph
and lower pairedrange>0 in BOTH witnesses. RESET_ELIGIBLE_ADVANTAGE if gain<-.01
and upperrange<0 BOTH. Otherwise NEITHER_FROZEN_MARGIN. Symmetric, no fallback
metric. All groups/folds and negativecases retained. Original mask/count errors
are UNADJUSTED, not new conditional forecasts and NOT joint acceptance checks.
Do not call this a rerun/backfill of E1124 or its old joint rule. A failure says
the registered within-population advantage is not established, not equivalence.

## Execution and continuation

Code/tests/auditor frozen before native event solves. CPU<3minprod/<3minaudit,
900s/phase,32MiBnewoutputs, per-fold/linecheckpoint; notify/check actualusage
beforelongrun/aftermeaningfulblock. Allartifactsinside repo, preservepartial/
support/numericfailure, no post-outcome repair. Plain-language report, records,
localseal/commit, then nextjustifiedaction whileallowanceremains. E1125is actual
native score discrimination, not a preparation-only block. Free-line recurrence
can follow with selection explicit; no new generic apparatus justified by itself.
No certified novelty/breakthrough, meanings, cloud/contact/push/publication/reset.
