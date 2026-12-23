_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1628 — Compare matched piece laws with all piece widths withheld

## Fixed sources and matched information

Use only exact E008 strict derived TRAIN conversion and saved spans,
once per phase. The bounded history miss is reconciled through E008,
E1588 and E1613–27. Preserve both strict witnesses, source spans,
original identities and every retained word. Omit actual manuscript
word one. No raw, protected, image or outside input, older payload

All models receive only the retained layout, word role and exact
literal word length at prediction. Fit E1624's JOINT, LATENT and
INDEPENDENT piece laws off-fold using observed training spans.
For each retained word role and literal length, fit one shared
distribution of ordered width vectors from other physical folds.
Use the empirical counts and add eight pseudo-occurrences of
the all-singletons vector. A new role-length cell has only that
fallback. No true query width or word is used to choose a vector
or limit the allowed literal strings. Each predictor has positive
mass on all literal words of the supplied length.

For each supported width vector, multiply its probability by the
complete piece-content probabilities, then sum over every vector
to get the observed literal word's probability. No maximum path.
Compute a stable scaled sum in each of two independent orders.
The common width prior and exactly matched individual-letter
marginals preserve marginal parity after mixing over widths.
Actual vector presence in the prior support is a separate
diagnostic and does not gate or affect any forecast. Generated
strings need not canonically re-encode to the sampled vector.

## Frozen decision and diagnostics

Require 200 eligible words in 20 groups and 80 off-fold novel words
in 15 groups with a positive fitted width-vector option containing
a multi-sign piece, in both readings. Novel means the literal word
is absent off-fold. Retain every eligible word and the novel subset.
Compare equal-group log2 probabilities and 2,000 fixed paired group
draws at 1628000 plus ten times witness index plus cohort index.
JOINT_GAIN_WITH_WIDTHS_WITHHELD requires JOINT over both rivals
by more than .02 bits with lower bound above 1e-10 in both views
and both cohorts. Otherwise unresolved or support nonpass.

Generate 39 complete cohorts per law/view from the same width
prior and actual length and role layout. Exact integer draws use
1628100 plus 1000 times witness index, 100 times law index and
zero-based replicate. Preserve every hash and group histogram.
Keep E1624's distinct duration and adjacency decisions. JOINT
medians must be within .05 of native i S2, S3 and D in both
readings, with both rival D medians more than .05 away and native
outside all of their reference draws. Separate adjacent repeat
and substitution adequacy requires both within two per thousand
of JOINT medians and inside both finite ranges in both views.
Report e separately. Neither diagnostic rescues a score nonpass
or establishes a complete generator, physical units or meaning.

Verify normalization over all 676 invented two-letter outcomes,
multiple paths with exact width weights, matched marginals after
mixing, singleton fallback, held-fold support, actual gzip JSON
Lines and complete saved audit. Estimate roughly one to two
minutes total on CPU. Hard caps 180 s, 512 MiB, 16 MiB final and
4 MiB progress per phase. Checkpoint each completed law and view.
Preserve first failures and retire unused passes. No retry,
changed prior, changed width menu or other source.
