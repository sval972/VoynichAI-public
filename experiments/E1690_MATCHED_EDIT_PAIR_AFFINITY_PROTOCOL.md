_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1690 — Do specific sign pairs predict unfamiliar variants beyond destination frequency?

## Bounded decision

This is the independent TRAIN question in
`20261107_POST_E1689_TRAIN_PRESELECTION.md`. Its design uses no
E1689 source rows, outcome or artifact.

1. Select a normalized one-edit choice at common novelty and donor
   budgets. E1683's uniform editor improves strict novel forecasts.
   E1688's vocabulary calibration leaves too few adjacent relatives.
   E1286 and E1411 examine donor distance and uniform substitutions.
   E1589–90 give reachability bounds. These do not distinguish an
   editor preferring particular sign pairs from one preferring
   destination signs common in ordinary spelling. The models here
   share the same fitting folds, observed history and feasible edits.
2. Park retuning recency or fresh-coverage stage definitions.
3. Park new protected/source inputs. This is independent TRAIN work.

## Exact source and common information

Use pinned E008 strict derived TRAIN once per phase. Bounded SHA
history UNKNOWN, reconciled through E008, E1588, E1620 and E1670/83/88.
Keep the exact 3,047/7,704 admitted and 816/1,850 off-fold novel
occurrences, role, length, endpoints, layout and past same-shape page
history. Omit the actual first word. No old result payload, protected

Reuse E1688 SHARED as the baseline. The fresh coverage estimate
theta and earlier novel count h give identical observed-history
membership forecasts to all laws, (7*theta+h)/(7+n). Use the same
baseline spelling law conditioned inside either membership branch.
NO_EDIT leaves this law unchanged. In the novel branch, other laws
use edit probability n/(7+n) if an admissible donor exists. Choose
uniformly among earlier occurrences that can make at least one
one-interior-change word absent from the stock. For each donor use
its weighted replacement law conditioned on producing such a word.
Without an admissible donor use the baseline. Familiar spelling is
unchanged. Novelty is selected by the model, with no target label
provided in scoring or generation.

## Equal-support edit laws

All choose the interior position uniformly before conditioning.
All give positive weight to every different sign.

- UNIFORM assigns equal replacement weights.
- FREQ uses one plus the destination-sign frequency at the same
  role, length and absolute interior position in the outer fit.
- PAIR multiplies FREQ by a smoothed affinity for the unordered
  donor/destination sign pair. From distinct outer-fit types,
  count every pair of same-shape types differing at one interior
  position once. Let C be that sign-pair count, and d(s) the
  number of its incident edges at sign s, pooled over all shapes
  and interior positions. With total edge-end count D, use
  (2+C)/(2+d(s)*d(t)/(D-1)). If D=0, use factor one.
  The denominator controls the graph endpoint marginals under
  uniform pairing. This is an association model with no direction
  or alphabet claim.

Normalize replacement weights per donor sign and position.
Normalize again over each donor's unseen one-edit outcomes.
Retain both independent witnesses, outer-fold graph and fit hashes,
and weighted path counts. Uniform support ensures the edit models
can differ in probability without a reachability advantage.

## Decisions and owned qualification

Require 50 strict-novel words in 12 groups, and 30 positive strict
novel edit-hit words in 10 groups per view. Strict novel means absent
from both external stock and earlier admitted same-shape history.
Primary PAIR must beat all three rivals by >.02 bits per strict-novel
word and have positive lower endpoint in both views. Report all-word
forecasts and FREQ versus UNIFORM separately. Use 2,000 paired group
draws at 1690000 plus twice view index plus cohort index.

Generate 49 cohorts per law and view. Use a shared seed
1690100 + 10000*view index + replicate for membership decisions
and spelling seed 1690200 + 10000*view index + 100*law index +
replicate. The membership stream is separate from spelling draws.
Each model uses its own earlier spellings. Verify identical
membership decisions under that stream across all laws. Use E1672's
unchanged joint panel and thresholds, retaining strict conditional
scores separately. Rejection for an edit or base novel draw has a
65,536-attempt safety stop classified as incomplete.

Qualify known-answer affinity and frequency cases, graph and
probability reconstruction, no donor leakage, membership equality,
native layout loader, full-size owned envelopes and complete audit.
Expected under two minutes per phase. Hard 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Preserve failures and retire unused
passes. No native retry or scope expansion.
