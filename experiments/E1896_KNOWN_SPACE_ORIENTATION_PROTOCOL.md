# E1896 - Does usual fragment orientation identify a removed space?

## Decision

E1883 finds an advantage for properly oriented fragments over fully
swapped fragments on unfamiliar Voynich body words, across the admitted
recorded alternatives. This advantage could come from ordinary within-word
spelling direction, or it could help distinguish a deliberately removed
space. Test the contrast on a known historical edition, where both kinds
of string and all interventions are known. E1860's complete-word fusion
detector established recoverability on these cases. E1877 adds within-
and across-word associations at the join under a whole-piece law.
E1867 studies intact lines. Neither directly tests E1874's proper-fragment
orientation difference on the matched removed-space assignments.

The main question is whether orientation alone identifies known positive
cases. A secondary question is whether it improves the established
complete-word detector, at a frozen additive weight. Strong orientation
on both removed-space and intact strings can coexist with no discrimination.

## Exact historical scope

One new producer and auditor pass for each of two derived E013 files.

| File | SHA256 |
|---|---|
| data/processed/E013/v1/aligned_records.jsonl.gz | 3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d |
| results/E013/v1/runs.jsonl.gz | 654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f |

The bounded history lookups returned UNKNOWN. Reconcile the exact
identities and repeated historical use through E013, E1602, E1860,
E1867 and E1877. Earlier phases stay closed. No Voynich manuscript
records, raw edition, images, protected corpus, network, or earlier
historical data payloads. No retry. Check the new per-fold match hashes
against E1877's closed metadata. Preserve the two editorial forms
and the deliberately removed boundaries.

## Matched comparison

Rebuild E1860's removed-space and intact assignments using its exact
page folds, construction, same literal width and page, known components,
novel complete form, conflicts and plausible cut controls. Expect 2,928
abbreviated and 2,801 expanded assignments. Fit only outside each page
fold. Use E1874's normal and swapped proper-fragment laws with the
same cut weights. Blend each with the common width-conditioned
spelling law at a fixed half. This matches the FUSE blend and treats
both orientations equally. No weight is fitted on assigned cases.

For each candidate, DIR is the log probability under normal orientation
minus its log probability under swapped orientation. NORMAL and SWAP
alone use the corresponding improvement over the same spelling baseline.
FUSE is E1860's established independent full-piece blend. FUSE_PLUS_DIR
adds the orientation log score at unit weight. Each detector's difference
between the two candidate scores is the log odds for which candidate
underwent an intervention. Convert it to a normalized two-option score.
The additive detector is a fixed comparison of odds, with no claim about
a joint generative interpretation. Retain mean DIR for the positive and
intact forms separately. The endpoint is assignment of the altered piece.
The study does not test the inverse location of the cut.

## Frozen decision and resources

Require 25 page events and 200 pairs per editorial form. Weight pages
equally. Use 2,000 group draws with seeds 1896000 and 1896100 plus
contrast offsets and every single-page deletion. FUSE must reproduce
its known matching and positive benchmark. DIR needs gain over blind
odds above .025 bits per assignment at the point and every deletion,
a positive group range and more than .55 accuracy in both forms.
FUSE_PLUS_DIR needs gain over FUSE above .005 bits at the point and
every deletion and a positive group range in both forms. Report NORMAL
versus SWAP in assignment score using the .005 margin, and descriptive
orientation means in each arm. Exact acceptance is scoped to this
injected intervention and provides no native boundary authentication.

Check normalization, nondegenerate directions, FUSE reproduction,
matching and both full-size invented phases. Expected under 120 seconds
per phase. Hard 300 seconds, 512 MiB and 16 MiB output. Checkpoint
each fold. Preserve source journals and original failures.
