# E1821 — Exact widths leave little residual in the page-inventory comparison

## In plain language

We kept the words actually used in each page and fixed
both recorded word lengths at every slot. Then we
calculated the expected balance of single and double
edits if equal-width spellings were placed at random
across lines.

The remaining point gaps are smaller than .001 in
both sign maps, and the group ranges cross zero.
Without fixing widths, the point gaps are larger.
This comparison leaves exchangeable placement within
the supplied page inventory open. Next allow words
to move between pages of the same physical group to
test whether the page inventory itself matters.

## Frozen evidence

**UNRESOLVED_FIXED_WIDTH_TRIPLES**, **AUDIT_PASS**.
All four panels have 4,485,435 center contexts in 36
groups. EVA has 2,594,128 mobile contexts and STA1 has
2,786,280, across 30 mobile groups in each. Aligned
observations and conditional expectations coincide
between the related witnesses.

| Units | Observed single / double | Fixed-width expected single / double | Fixed-width contrast gap | Width-free gap |
| --- | ---: | ---: | ---: | ---: |
| EVA | .057884 / .005322 | .058420 / .005428 | −.000325 | −.002198 |
| STA1 | .086506 / .014420 | .087546 / .014637 | −.000606 | −.005351 |

The contrast is one-edit rate minus twice double edits.
The EVA deletion range is [−.001067,+.000119], and the
STA1 range is [−.001356,−.000170]. All group ranges
cross zero. None meets the .002 margin.

The expectations condition on the exact page vocabulary,
role, class and width at each slot. The study concerns
the placement of these words. It leaves production of
the page vocabulary, physical order and meaning open.
Between-group uncertainty does not give an exact
conditional permutation probability.

Freeze `af90d1a2d7bb64e46fc6479e073ca01c6f8e8f88`.
Both exact E008 derived TRAIN passes closed. Producer
23.77 s, auditor 36.03 s, under 100 MB, maximum audit
delta 4.34e−19. [Protocol](../experiments/E1821_FIXED_WIDTH_TRIPLE_ALLOCATION_PROTOCOL.md)
and closure.
