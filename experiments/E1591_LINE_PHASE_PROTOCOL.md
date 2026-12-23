_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1591 · Does an alternating phase advance across a recorded line break?

## Sources and fixed pairing

Use the exact E008 owned TRAIN conversion archive and both E1108 EVA boundary
eligibility ledgers, one pass per file and phase. Three history lookups
returned UNKNOWN and E008, E1108, E1153 and E1364 reconcile earlier exposure
and closed scopes. Check original source hashes, roles, folds, page, numeric
locus and source offsets. Use all 682 ZL and 1,575 IT strict lines. Nonstrict
records supply role and count checks only. No raw, image, protected, external

Keep only verified consecutive eligible links wholly inside the strict frame.
Reject marked breaks, gaps and any pair crossing a page or group. Select
disjoint pairs greedily in recorded page and numeric locus order, with no
derived row-index ordering, outcome or length selection at this stage.
Preserve all original rows, eligible links and disjoint choices. The primary
contrast uses all selected pairs whose first line has an odd total of
canonical grouped signs. These are the links that distinguish phase carry
from a stable phase. The recorded order is a condition of the analysis.

## One observation model shared by three rivals

Predict all q-opening indicators after the first manuscript word in each
line. Its grouped length advances the phase, but its opening is unused.
Give the recorded word count and lengths and each previous word's y flag.
Fit phase-free q probabilities on other physical groups with the existing
five folds. A half-count global prior smooths the coarse cell of previous-y,
word-slot parity and role (second, body or final) with 24 prior events. The
fine cell adds each current literal and canonical length and previous
canonical length, individually capped at eight, with 32 coarse prior events.

Let the prefix parity before each predicted word count all grouped signs
in earlier words of its own line. Separators do not advance the phase. An
unseen initial binary state adds a positive log-odds shift when it agrees
with the prefix parity, and its negative otherwise. The shift is selected
from 0, .125, .25, .5 and 1 by complete marginal log probability on isolated
other-fold lines. Uniform initial phase is integrated. Differences at most
1e-10 from the best choose the smaller shift. No fitted pair outcome or
phase-specific prior enters the selection.

**CARRY** shares a latent state across the pair, flipping it after an odd
first-line total. **STABLE** shares the same state with no flip. **RESET**
independently draws each line's state. All three have the same single-line
marginal, nuisance fits, and data budget. Complete paired q-vector densities
are normalized given the supplied covariates. The experiment does not score
complete glyphs, words, lengths or an unconditional line generator.

## Support, decision and preservation

Both readings need at least 24 disjoint odd pairs in at least eight groups
where both lines have both within-line parities represented. After fitting,
require those same minima among pairs with a nonzero off-fold shift. On a
geometry or fitted support failure retain the original ledgers and completed
fits, with no paired contrast. A selected zero shift is an informative
limitation of the assay, with no verdict about cross-line carry.

If supported, score **all** disjoint odd pairs, including any that contribute
no contrast. Compare all laws using equal-group bits per original odd pair
and 2,000 paired group draws at seeds 1591000 and 1591001. A winner must
exceed both rivals by more than .03 bits per pair with positive lower 95%
endpoints above 1e-10 in both readings. Otherwise return unresolved. No
one-view, subgroup, phase grid, unit, link or threshold rescue. A winner
would differentiate these conditional models. It could also reflect a
layout effect and would supply no cipher, historical order, language or
meaning.

Owned controls verify normalization and known true laws over every paired
binary vector, the odd/even distinction, selected positive and zero shifts,
and the entire compressed adapter, role, geometry and finalizer paths.
Verify with independent log-probability arithmetic and a retained complete
auditor candidate. Hard caps 240 seconds, 512 MiB, 16 MiB encoded result and
4 MiB progress per phase. Expected under two minutes. Checkpoint geometry,
each fold fit and pair-score completion. Preserve all partials at a failure,
retire unused passes and run no native retry. Retained-output serialization
correction may use only complete saved outputs without changing any scope.
