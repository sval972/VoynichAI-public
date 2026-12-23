# E1673 — Fixing page vocabulary leaves the short-range ordering question open

## In plain language

The earlier models generated too few adjacent words that differ by one
edit. Here we kept each page's exact spellings and how often each
occurred. A spelling could move only to a position of the same length,
endpoints, line role and known-or-novel status on that page.

This reference came close to the observed adjacent rate. The remaining
excess was about 1.1 pairs per 1,000 in ZL and 3.1 in IT. Both ranges
included zero. The stronger adjacent-versus-distance-two result also
missed. The comparison leaves local ordering open. It shows how much
closer a model can come when it is given the actual vocabulary. Next
we will test whether novelty is better predicted by leaving out an
entire manuscript group while fitting, instead of one occurrence.

## Frozen evidence

UNRESOLVED_FIXED_VOCABULARY_ORDER, AUDIT_PASS 2.665e−15.
Freeze b1957855f0665eb11f8d610636decb14e6fdd000. All 3,047/7,704
E1672 positions reproduce. Adjacent mobile pairs are 129 in 16
groups and 409 in 25. Distance-two mobile pairs are 120 in 16
and 364 in 20. All support gates pass.

| Excess over the exact reference per 1,000 | ZL mean [range] | IT mean [range] |
|---|---:|---:|
| Adjacent one-edit | +1.101 [−3.349,+4.869] | +3.104 [−1.730,+6.914] |
| Adjacent minus distance-two | −2.606 [−9.564,+3.118] | +3.128 [−2.442,+8.473] |

Reference upper-tail counts from 199 assignments are 64/152 ZL
and 9/24 IT for the two endpoints. All 398 assignment hashes
agree. Neither joint positive nor joint small-residual criteria
pass. The page inventory includes exact recurrence counts and
fixes membership, so this is a conditional explanation check.
It gives no historical copying or word-meaning evidence.

Two exact E008 derived TRAIN passes closed. Producer 8.17 s and
auditor 9.09 s, under 164 MB. No raw, protected, images, outside
input, earlier result payload or retry.
