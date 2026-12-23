# E1317 — Can Currier annotation cohorts account for the spelling gain?

4 November 2026. Cycle 49 block 2. Prospective TRAIN comparison.

E1316 favored separate leaf profiles over one profile for an
entire fold, given exact word lengths. A shared profile within
the same recorded Currier category could account for that gain.
Leaf-level differences would instead predict a residual gain for
separate draws within those annotated cohorts. E1142 fitted the
profiles with A/B annotations and kept query annotations hidden.
E1157/E1158 measured length patterns alone. E007 lacked the
overlap needed to attribute variation to writer, section or
Currier category. This comparison tests predictive sufficiency
and leaves causal attribution open. Park additional label
partitions, priors and lifetime grids.

Use one phase-matched E1316 scalar result and the exact E1142
TRAIN metadata frame per phase. Both are previously audited
derived outputs. The two source-history checks and manual
reconciliation bind the recorded hashes. Reuse only the class
labels, source identity joins and original conditional spelling
and shape class log probabilities. Verify the exact 682/1,575
lines and 43/45 groups and the original folds. A leaf is marked
A or B only when the E1142 frame classifies it unanimously.
Unknown or mixed groups retain their own singleton cells. Keep
every group. No rereading E007 or word sources, no new fit,
protected data, images or acquisition.

LEAF shares a latent profile within each leaf. ANNOTATED shares
one within each original evaluation fold and known Currier
category. COMMON shares one across each original fold. All
use the same fixed profiles and prior. ANNOTATED supplies the
category partition but does not choose a particular class from
the annotation. Both reference models receive the same
annotations. Unknown singleton treatment gives no residual
advantage for those groups.

Use E1316's exact conditional likelihood quotient, integrating
profiles before subtracting length log probabilities. Check the
original LEAF minus COMMON result before testing effects.
Require at least ten leaf groups in multi-leaf known annotation
cells spanning at least three folds in each view. Otherwise
preserve the support result without the new contrast.

Primary pooled bits per noninitial word is LEAF minus ANNOTATED.
Use 2,000 paired group resamples within original annotation
cells, preserving cell sizes, folds and singleton groups. Seeds
1317000/1317001. A residual requires both means above .01 and
both lower bounds above zero. Annotation sufficiency requires
both residual means and upper bounds below .01 and ANNOTATED
minus COMMON above .01 with positive lower bounds in both views.
Otherwise unresolved. Report all contrasts and support, with no
alternative grouping or margin rescue.

Verify normalization, group/label isolation, singletons, paired
resampling, and the original reference on owned and archived
data. Use alternate mixture arithmetic in the audit. Expected
under one minute and 8 MiB per phase. Hard limits 300 seconds
and 32 MiB. Four derived TRAIN file passes total. Preserve any
original failure.
