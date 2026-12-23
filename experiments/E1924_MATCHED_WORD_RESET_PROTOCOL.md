# E1924 - Do recorded training boundaries improve unspaced sign forecasts?

## Decision and evidence

E1923's audited whole-row page model still yields less
than half the recorded repetition.
The strong continuous forecasts in E1922 do not
explicitly model word starts and endings. This test
compares a model that restarts its spelling process at
each latent segment with the same model trained on
misplaced internal boundaries. It asks whether the
recorded training boundaries predict a new unspaced
string beyond its sign lengths and word-width
inventory. A strong continuous model is a separate
benchmark.

E1900–13 largely conditioned on the actual sign
string to predict spaces. E1180 hid counts and tail
spaces and compared two old profile laws using a
shared count process. The present target is the
whole sign sequence at known length. The essential
contrast is the same capacity trained with recorded
versus relocated cuts on identical training signs
and width geometry. Their exact scopes remain closed.

Select this test over another sign-row prior grid
or an E1921 swap rescue. If true boundaries help,
recorded divisions contain predictive information
for generating signs. They may mark conventions
other than physical words. If both renewal variants
lose to continuous context, a real-over-decoy gain
can still be informative about the supplied labels.
If the real and decoy laws are equivalent, the
specific reset model has no practical benefit from
correctly placed internal cuts.

## Source and matched fitting

One producer and one independent auditor pass on
the exact E008 eligible strict EVA TRAIN archive.
Literal SHA lookup UNKNOWN, manually reconciled
with E008 and E1900/E1912/E1922–23. Retain the
original folds, groups, witnesses and uncertainties.
Do not access raw, protected, image, external or
other-witness sources. Earlier exact passes stay
closed.

For each training line preserve its continuous
signs, total length, count, first and last widths,
and multiset of interior widths. Shuffle only the
interior widths once using a new fixed seed hashed
from E1924, the witness and locus. Do not reject
unchanged permutations. Recut the original signs
by these widths to obtain the decoy training view.
A line contributes to support if at least two
recorded interior cut locations are displaced.
Require 150 such lines across 25 groups in each
view. All lines remain in the study if supported.

Fit the E1900 SPELL architecture independently to
each view of the other-fold words, with the same
roles and matched capacity. It generates each word
with its letter distributions conditioned on assigned
width, role, position and at most two preceding signs
within the word. Use the exact inherited smoothing
and a common fixed 25-sign alphabet. If a fold omits
signs, distribute the model's UNKNOWN mass uniformly
over omitted signs. Otherwise remove its spare
UNKNOWN by exact renormalization at each position.
Assert that both fits have the same original sign
inventory and aggregate glyph counts.

## Complete likelihood

Supply only the held line's unspaced length and
its text as the scored target. Use the original
E1900 first, middle and last width priors with their
geometric smoothing and continuation factor.
The width counts in both fits are exactly equal.
Sum the product of width factors and spelling
probabilities over every partition of at least
three segments and divide by the width-only sum
at that length. The conditioned width normalizer
and any final constant are common. This charges
complete probabilities for the entire same string.
It receives no true query word count, cuts or
edge signs as additional inputs. STATIC_TWO is
the original E1922 unspaced letter law on the same
fit signs, with its full first-pair score. All three
models normalize at the same specified length.
No query signs are added to the fits.

Compare RECORDED against DECOY and STATIC_TWO,
with the decoy-static difference also reported.
Weight signs within physical group and groups
equally. Use all deletions and 2,000 fixed group
draws with seeds 1924000/1924100 plus contrast offsets.
To win against a comparator, the group mean and
every deletion must exceed .01 bit per sign and the
lower interval must exceed zero in both witnesses.
Both comparisons must win for a joint recorded-boundary
forecast gain. A gain over decoys alone retains its
own outcome. Report equivalence only if means, full
intervals and all deletions fit within ±.01. Other
supported cases remain OPEN. This is an annotated
training comparison and supplies no independent
word meaning or physical boundary.

Validate full binary normalization, conservation of
role-specific widths and sign inventories, forward
and independent reverse graph sums and two full
invented stages before native. Expect up to eight
minutes per phase, with local CPU, 15-minute and
512 MiB caps and under 4 MiB output. Checkpoints by
fold, all failures preserved and no retry or backfill.
