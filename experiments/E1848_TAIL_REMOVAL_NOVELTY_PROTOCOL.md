# E1848 — Does removing the last two signs remove excess final-word novelty?

## Bounded decision

1. Select exact novelty after removing a fixed short ending. E1847 finds a stronger final novelty gap in both Voynich witnesses than in one known edition. E1839–40 and E1843 bound particular observed donors, leaving unseen stems possible. E1842 compares generated role laws and has no novel-final score winner. E1696 tests role-based novelty floors and E1468–69 test reversible rotations. The new comparison gives all three projected vocabularies identical training exposure and actual final/body slots. If excess novelty depends on an unusual ending on an otherwise role-neutral retained beginning, removing the last two signs should erase the excess more than deleting the first two. If familiar endings coexist with role-specific beginnings, a retained-prefix excess can survive.
2. Park another donor radius. E1843 already excludes the combined observed short-change scope for a majority.
3. Defer another known-text comparison until this basic localization is decided. Use one exact E008 derived TRAIN pass per phase. The literal SHA lookup returned UNKNOWN within bounded coverage, manually reconciled with E008 and E1839–47. No historical payload, protected data, raw, images, outside source or native retry.

## Fixed targets and projections

Use each strict witness separately. For every final at least four signs long in both representations, collect noninitial nonfinal words on its line with identical paired EVA and STA1 widths. This is the same matching rule as E1847 with the minimum widths required for deletion. Retain all those matched lines for every projection. Keep both representations separate and match original widths only.

For the active unit string compute three forms. FULL is unchanged, PREFIX removes the last two signs and SUFFIX removes the first two signs. Apply each projection to every original fitting token, including first words and short tokens, with ordinary slicing even when a projection is empty. Neither training token count nor original matched layout changes. Use E1847's exact 3,000-token sampling probability from the other folds on the projected vocabulary. No observed query or first word enters its own fit. Calculate final minus body expected novelty in each projection. Equalize body candidates within line, then lines within physical group, then groups.

## Decision

Require 20 physical groups, 120 matched lines and 40 matched lines with different FULL candidate probabilities in every view. Require the restricted FULL baseline to retain a positive gap under the same .02 margin, all deletions and positive lower 2,000-draw endpoint. For positive retained-prefix evidence require PREFIX to pass the same rule in every view. For ending localization require PREFIX's full, deletion and resample values inside ±.025 and require SUFFIX minus PREFIX above .025 in full and every deletion with a positive lower resample endpoint in every view. Retain both paired attenuation contrasts, FULL minus PREFIX and FULL minus SUFFIX, descriptively. Use seeds 1848000–03 by witness and unit and common group draw indices for all contrasts in a view.

Removing signs necessarily collapses vocabulary and lowers novelty. The relevant effect is the change in the final-minus-body gap at the same original slots, with a same-size deletion at the other end. Prefix persistence shows remaining role-associated differences in observed beginnings. It does not identify a hidden stem or prove that a writer changes one. Ending localization also does not establish a historical mechanism or meaning. A weak or missing baseline is unassessable for localization.

Qualify fixed-cohort projection, original fitting budget, exact absence probabilities, paired group contrasts, positive/equivalence outcomes and both complete invented phases. CPU under one minute expected per phase, hard 180 seconds, 512 MiB and 16 MiB output. Save fold/view checkpoints and compact group statistics. Preserve partials and retire unused passes after failure.
