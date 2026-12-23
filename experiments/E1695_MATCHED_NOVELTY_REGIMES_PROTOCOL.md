_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1695 — Does vocabulary familiarity vary together across word shapes?

## Bounded decision

1. Select a binary joint comparison at identical shape marginals.
   E1688 improves familiarity forecasts and leaves joint generation
   unresolved. E1681 tests cross-page spelling preferences with
   membership supplied. E1686 lacks support after matching singleton
   totals. E1142 and E1536 concern persistent profiles with different
   targets and information. This study predicts membership itself.
   A shape-local repertoire permits within-shape dependence without
   correlated deviations across shapes. A page regime predicts
   cross-shape deviations within a page. A physical-group regime
   also predicts such deviations across its pages. The compared
   models have the same complete single-shape probabilities.
2. Park another mixed-cut or fresh-mass retuning after E1692–94.
3. Park further source, physical and protected access.

## Exact scope and common gate

Use pinned E008 derived TRAIN once per phase. SHA history UNKNOWN,
reconciled with E008, E1588, E1620, E1670/74, E1681/86/88 and E1694.
Reproduce 3,047/7,704 admitted words and 816/1,850 off-fold novel
occurrences. Keep role, layout, source offsets, literal shape
and both witnesses separate. Omit the actual first word. No
prior result payload, protected roles, images, raw, outside input

Reuse E1688's nested off-fold SHARED estimate theta. Each page
shape retains its own earlier admitted membership history. If h
out of n earlier words in this cell are unfamiliar, its next
probability under sign s in {-1,+1} is (7*theta_s+h)/(7+n), with
theta_s=theta+s*eta*theta*(1-theta). Eta is common across rivals.
For each outer fit choose eta from {0,1/4,1/2,3/4,1}, maximizing
the independent single-shape mixture score on E1688's fitting
events grouped by their original page and shape. Use equal-group
mean bits and resolve ties within 1e-12 to the smaller value.
The two nested fit stages use no outer target labels.

- SHAPE samples an independent fair sign for each page shape.
- PAGE shares one fair sign across shapes within a page.
- GROUP shares one fair sign across all pages of a physical group.

Charge complete normalized membership sequences by summing their
likelihood over hidden signs. All share each page-shape marginal
law. PAGE and GROUP also share each single-page joint law. Earlier
binary outcomes are latent in generation and observed only in the
corresponding sequential score. Exact word identity is unnecessary
for prediction after the membership outcomes are determined.

## Frozen score and panel

Require 1,000 admitted words, 20 groups, 500 cross-shape
within-page pairs in 20 groups and 300 cross-shape between-page
pairs in 15 groups per view. Use equal physical group bits per
word, 2,000 paired draws at 1695000 + view index. A winner must
beat both rivals by >.02 bits with positive lower endpoints in
both views. Report PAGE minus SHAPE and GROUP minus PAGE as
separate discrimination questions. A fitted eta of zero is a
valid indistinguishable case.

Generate 49 binary cohorts per law and view using
1695100 + 10000*view index + 100*law index + replicate.
Use the same fixed layouts and each model's own earlier labels.
Report novelty rate and the mean product of residual novelty
labels for cross-shape pairs within a page and between pages
of a physical group. Center each slot by its exact common
unconditional expected novelty, obtained recursively under the
shared gate. Fix pair denominators by layout. All observed rates
must be in the generated envelope and within five per 1,000 of
its mean in both views. This panel predicts binary membership
and its dependence. It does not generate spellings.

Qualify normalization, exact matched marginals, deliberately
correlated and discordant shapes, inner fit identity, native
layout loader, full-size invented input and audit. Expected under
one minute per phase, hard 180 s, 512 MiB, 16 MiB final and 4 MiB
progress. Preserve failures and retire unused passes. No retry or
scope expansion. This is no historical state, topic, language or
meaning claim.
