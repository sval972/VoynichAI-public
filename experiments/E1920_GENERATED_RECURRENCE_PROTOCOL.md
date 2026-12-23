# E1920 - Word recurrence from generated unspaced sign sequences

## Manuscript decision

E1915 retains predicted recurrence after supplying exact
local short-sequence composition and shuffling longer order.
E1919's PAGE_BACKOFF and STATIC_TWO use the same prior
mean next-sign probabilities, with only a small difference
in their whole-sequence forecasts. Cross-line exact
repetition is rare, so similar average scores do not
guarantee similar repetition. Does introducing page-shared
variation only in the stronger model's backoff account for
an important amount of the manuscript's recurrence?

PAGE_BACKOFF predicts more exact cross-line repetition
than STATIC_TWO if its page-shared variation supplies the
needed dependence. Equivalence would restrict that specific
explanation, especially if both generate too little.
A material increase could still leave a marked deficit
or overprediction. Counts and unfamiliar-form rates check
whether the effect follows a large shift in the amount or
composition of inferred words. Preserve the true ordered
line forecast and recorded words as distinct references.

Selected over tuning the low-order prior and over shuffles
requiring the actual target's composition. E1132 and E1174
use different all-channel policies for signs, spaces and
line stops. E1136 supplies true glyph streams and word
counts. E1915 also supplies the line's actual unspaced
transition histogram. Here neither generator receives the
target's signs, cuts, word count or local sign counts.
E1174's original unconditioned stage remains closed.

## Support, source and model

Use one producer and one auditor pass on exact eligible
E008 strict EVA TRAIN. The known hash history lookup is
UNKNOWN; reconcile the conversion source, separate
witnesses, split and E1908/E1912/E1915/E1919 reuse by
manual records. Retain the exact E1919 page and line
geometry and five held folds. Reuse E1912's fixed nested
BEFORE/SPELL line weights and fitting population. No new
raw, historical, image, protected or network scope.
No earlier exact experiment is reopened.

Both generators receive only existing line lengths and
page/group membership. Sample the common E1916 first-pair
law and the exact E1919 continuation law. Use integer
tickets to choose from fixed other-fold trigram counts
or from the corresponding smoothed backoff row of mass
20. STATIC_TWO draws the latter from its fixed
other-fold one-context distribution. PAGE_BACKOFF uses
the same base distribution for new draws, with a Pólya
update among the earlier draws from its own backoff
channel at the same last sign. Reset at each page.
Fixed-channel draws do not update that urn. This
generates the E1919 joint distribution even though
its observed-string likelihood integrated out branches.

Generate exactly three paired cohorts with line seeds
from the fixed E1920 namespace, witness, locus and draw.
The models get the same seed for each such identity.
Use sorted training-symbol and literal locus keys.
Retain every generated string through its per-line hash
and check complete independent replay. At least 100 lines
from multi-line pages in at least 25 groups per witness
are required before scoring. Keep all eligible lines
and groups, including singletons.

## Readout and decision

Apply the exact count-free E1912 line-mixture partition
posterior to every generated stream and the ordered
actual unspaced streams, without giving that model the
recorded counts or cuts. Use the recorded words
only to calculate separate observed references. Use
E1908's group-level expectation for exact cross-line
matches per pair opportunity, plus word count and
novelty. Average groups equally and use all deletions
and 2,000 fixed group resamples (1920000/1920100 plus
contrast and metric offsets). Preserve three separate
cohort points. These intervals describe group
variation on three draws rather than all possible
generated cohorts.

Require the point, every deletion and all three cohort
points of PAGE minus STATIC above +.001 in both
witnesses with lower group interval above zero to report
PAGE_ADDS. Use the symmetric rule to report
STATIC_ADDS. If all means, intervals, deletions and
cohort points meet ±.001 for recurrence, report
SHARING_NEAR_EQUIVALENT. The other supported cases
stay OPEN. Assess each generator against observed
recurrence by the same margins and directional rules.
Report whether the two model rates meet equivalence
with the observed on count (.25) and novelty (.03)
under the identical policy. Preserve any underfit or
overfit even if it shares a direction. Conditional fit
does not establish a generator of words or meanings.

## Qualification and boundaries

Check exact initial and backoff tickets, the sampled
latent routing identity against E1919's normalized
formula, support validation, independent integer
replay and complete invented phases. Use local CPU.
Expected up to ten minutes per pass, hard 20 minutes
and 512 MiB, under 8 MiB output. Save per-fold progress
and source journals and keep complete audited values.
No alternative draws, larger cap, retry or backfill
after native failure.
