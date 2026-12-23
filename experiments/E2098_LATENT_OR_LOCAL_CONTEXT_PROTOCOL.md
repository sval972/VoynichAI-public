# E2098 — Direct local context versus latent shorter spelling histories

## Information, data and fit

One exact strict E008 derived TRAIN pass per phase. Keep
individual typed words, original noninitial roles and the
literal page. Both separate witnesses use their existing
five physical folds. Fit all models on four folds and
score the fifth, cyclically. No held profile label, actual
first word, typed width, current q/y flag, fitting-stock
membership or future text enters the complete forecast.
The sequence law can see only earlier recorded words in
the same role and page. The pure local models can ignore
that history. No corpus annotations train profiles.

LOCAL1 and LOCAL2 are the usual pooled literal one- and
two-sign conditional transitions with separate start and
stop from E2089's tables on individual typed signs.
REDRAW and PAGE share two positive first-order typed
components, separately fitted for each noninitial role.
Fit on whole fitting words before the final shape
projection. Start from .85/.15 soft classifications
by either presence of interior literal i or the high
bit of SHA256 of the word. Apply the initial weighted
count step and twelve responsibility/weighted-count
updates. Use twenty pseudo-observations per transition
row from the pooled LOCAL1 law and one per prior mixture
count. At the start, there is no empty word transition.
Choose the larger raw build log likelihood rounded to
eight decimal places, breaking ties by seed order. Fixed
components and weights then enter both prediction laws.
Log all trials. This finite fit tests one concrete two-style
model. It need not find an optimal conditional style law.

## Common complete marginal and timing

Let S(w) index typed width, opening q, ending y and known
spellings in the exact fitting stock. Call the common shape
law C(S) the E2097 analytic shape mass before any page
reinforcement, recomputed on these four folds. For each
typed law, sum all paths of a given width and markers using
the same forward/backward dynamic program with a literal
singleton alphabet. Sum finite fitting words in each cell
directly, then subtract their raw mass for the unfamiliar
cell. If support is empty retain zero. Rescale each positive
base probability p(w) within its shape as
C(S(w)) times p(w) divided by p(S(w)). This defines a
complete normalized law for every possible typed word.
Evaluate width tables only through the largest width needed.
Above that table, support is entirely unfamiliar and the
underlying probability remains present. It contributes to
total unfamiliarity. Evaluate no novel reserve floor.

REDRAW uses fitted prior weights for every word. PAGE has
one hidden component per literal page and role, with the
same prior weights. Update by the probabilities of the
earlier words in that stream before the next prediction.
The first words have exactly the same mixture probability.
The predictive shape distribution C is identical in every
law and at every history, since each component has the
same C. Changes in shape alone cannot update PAGE.
Current shape is never supplied. Both models share one
normalized dictionary-free support and learned finite
fit-stock correction. Preserve the separate folds, states
and knowledge as in the fit receipts.

## Decisions and uncertainty

Primary endpoint is held complete bits per word with the
same full roster in all models. Report all six paired
contrasts. Require 1,000 targets and 20 physical groups.
Evidence for direct context requires LOCAL2 beating
LOCAL1 and both mixture laws in both views. A particular
mixture wins by beating LOCAL1, LOCAL2 and the other
mixture in both views. If both mixtures beat LOCAL2 and
the mirror is open, report a score advantage with the
persistence scale open. If LOCAL2 beats LOCAL1 and at
least one mixture is equivalent to LOCAL2 in both views,
report the tested error tolerance tie. Preserve every
unresolved or unsupported comparison. Test practical
score gain at .02 bits with positive group range and all
deletions meeting the margin. Equivalence uses the full
fixed interval and all deletions within the same margin.
On realized unfamiliar words report the same score,
requiring 150 targets and 15 groups. Subset selection
does not change forecast information.

Absolute diagnostics use the actual causal forecast at
lag one and three exact repetition on a common roster,
the E2096 known one-sign substitution event at the
previous observed eligible anchor, and total unfamiliar
probability. Prior word evidence is never updated with
the target before scoring. Expected repeat and finite
replacement mass are computed from the current complete
probability. Use 500 opportunities and 20 groups.
Replacement also requires 20 events in eight groups.
Use a .005 absolute margin on repeat and replacement
and .05 for unfamiliarity. These are conditional
checks rather than an unrestricted generated text test.

Use equal physical-group weights, 2,000 paired group
resamples, all deletions and 10^−9 arithmetic guard.
Seeds 2098000 plus 1000 per view, 100 per endpoint,
then contrast/model index. Endpoint order is all, novel
full words, lag one, lag three, replacement, total
unfamiliarity. Preserve the original support counts and
change nothing in response to outcomes.

## Verification and custody

Test exact same first chance, different later chances
under the two latent laws, and finite enumeration of
each whole-word normalization and common shape budget.
Recover two strongly different planted profiles and
exercise both full owned paths with source journals and
the real reader. Reconstruct both fold fits, complete
forward scoring, event support, group estimates and
checksums independently. Bound each phase at 240 s
and 768 MiB, with 1 MiB progress and 8 MiB decoded
results. Keep original technical partials. Retire
unopened phases after native failure. All actual passes
close after use. No native retry. No old result body,
annotation body, raw text, image, external or protected
data in this study.
