_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1121 — Whole-word memory does not improve the spacing result

27 October 2026. LEXICAL_CONTRIBUTION_NOT_ESTABLISHED; independent audit PASS.
Original E1120 spacing result remains positive and unchanged. Derived TRAIN only.

## Plain-language explanation

**Question.** Did the successful spacing predictor need to remember complete
words, or could short spelling memory explain its advantage?

**Approach.** Keep E1120's original complete-word mixture and local gap scores.
Remove the mixture's stored whole-word frequencies, using its same stopped
two-character spelling component instead. Match the original q-event probabilities
so that a changed q/y preference does not confound the comparison. Give every
system the same unspaced line and word count, and score all possible space masks.

**Finding.** Whole-word memory provides no improvement here. Removing it slightly
improves full-mask prediction in both transcriptions, by about .0035/.0037 bits
per possible gap, and also lowers the error of individual cut probabilities.
The short-memory comparator retains a clear advantage over the original local
gap rule. Thus E1120's result does not require its empirical whole-word component
under this comparison.

**Why it matters.** Apparently word-like spacing can arise from a small spelling
state reset at candidate boundaries. The positive earlier result cannot be taken
as evidence that a dictionary of meaningful words is required. This is a useful
distinction between two explicit explanations, not a demonstration of the actual
writer's process.

**Limitations.** The data are repeatedly used TRAIN leaves, the witnesses overlap,
and the full glyph line and word count remain supplied. Character counts were
learned from training word divisions, and compact q-event rates remain matched.
We have not shown that every finite-state model suffices, that word memory is
always useless, or that the signs/words lack meaning. No language is identified.

**Next step.** Remove the supplied word-count oracle. Test a properly stopped
finite-state spacing law against the local gap law while predicting both cuts
and their total number. First verify the short spelling law's proposed local
cut-state factorization; do not tune the closed mixture or q weights.

## Frozen ablation and sources

[Protocol](../experiments/E1121_EMPIRICAL_MASK_ABLATION_PROTOCOL.md),
[registration](../data/metadata/E1121_preregistration.json),
code freeze.

Only immutable E1120 model counts and per-line derived TRAIN records were used.
No E030/raw transcription, new source, image or protected data were opened.
E1120's source verification is reused by exact identities; this audit is not
another raw-source reading. The original 682 ZL / 1,575 IT lines, 43/45 physical
groups, five folds and 28,991/70,957 internal gap opportunities remain unchanged.

MIX is the original half-empirical/half-stopped-order2 WORD_QY. LM_ONLY_QY removes
empirical spelling mass within q/not-q classes. Its initial q probability matches
MIX's exact original mass; every later q probability matches the original MIX
adjusted rate for the preceding-y flag. Proper reweighting divides by the stopped
component's own event masses. Thus the underlying per-word event probabilities
match, while conditional mask distributions may differ. Both retain positive EOS.

All candidate segments and same-k masks are included; no maximum length, pruning,
preferred cut mask, new fit or mixture/context/q-weight search. Original MIX/GAP4
mask scores and marginals are reused exactly, not regenerated. The ablation
charges its own full mask normalizer and conditional cut marginals.

## Registered primary and descriptive contrasts

Positive MIX-over-LM gain favors empirical whole-word memory. Loss is bits per
available internal gap, aggregated within group then equally over physical groups.
Ranges are 2,000 fixed-score paired whole-group draws per witness, without refit.

| Witness | GAP4 loss | MIX loss | LM-only loss | MIX over LM [resampling range] | Pooled MIX over LM |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | .115057 | .076878 | .073394 | -.003484 [-.008027,-.000138] | -.002990 |
| IT EVA | .109729 | .094829 | .091160 | -.003669 [-.005878,-.001522] | -.001524 |

The primary requires MIX-over-LM>.005 with lower range>0 in both witnesses; it
fails both. The fixed ranges are wholly negative, with ZL's upper endpoint near
zero but well beyond numerical tolerance. They remain descriptive TRAIN stability,
not calibrated population evidence or an all-word-memory family rejection.
Twenty-five of43 ZL groups and33of45 IT groups favor LM over MIX; all other
groups and signed contributions remain in the machine summaries.

| Witness | MIX marginal Brier | LM-only marginal Brier | MIX improvement |
| --- | ---: | ---: | ---: |
| ZL EVA | .020837 | .020257 | -.000580 |
| IT EVA | .025134 | .024514 | -.000619 |

The joint calibration check also fails for MIX. Removing empirical memory
improves both proper joint probability and the registered marginal diagnostic;
no secondary result rescues the failed primary.

The descriptive LM-over-GAP4 gains are .041663 [.030920,.054893] ZL and .018569
[.013442,.023646] IT, with pooled .032797/.017527. These locate the retained
spacing advantage; they are not a newly registered acceptance of all short-state
writing mechanisms, an equivalence test or an overall adequacy claim. E1120's
MIX/GAP4 evidence remains its original result and is not counted as a new sample.

## Independent verification and preservation

Six scientific checks qualify exact reconstructed prior counts, complete LM-only
word densities in first/y/not-y contexts, matched q-event masses, EOS support,
exhaustive tiny masks, source/fold/cut identity refusal, independent score groups
and paired draws. E1120's qualified finite mask kernels and prior instruments are
reused by hash. Independent native audit rebuilds count tables and segment logs
with a distinct cumulative interior formula plus the independent transposed mask
recursion, without new producer law/score imports.

Verified 2,257 original derived identities, 2,592,128 new segment log weights,
2,257 complete-mask densities, 99,948 conditional cut marginals and 4,000 paired
bootstrap draws. Original baseline records match exactly. Maximum differences:
1.706e-13 in segment logs, 1.231e-13 bits/line and 1.002e-13 in cut marginals;
maximum new expected-cut residual8.243e-13, below the unchanged1e-8 bound.
No rescaling, tolerance change, failed native run or outcome-selected edit.

Production computation/checkpoint receipt40.95seconds, exit including output
hashing57.93seconds; audit21.86seconds. New outputs approximately29.1MB. All files,
metadata, old baselines, v1cost failure, original partials and source closures are
publication, push, contact, cloud or reset.

Close this exact empirical component ablation. Neither a translation, language
lead nor certified intermediate breakthrough follows. It does sharpen the next
mechanism question: how much spacing the bounded short-state law predicts when
the number of words is no longer supplied.
