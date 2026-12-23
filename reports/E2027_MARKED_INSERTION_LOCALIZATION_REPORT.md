# E2027 — A single insertion rarely describes documented abbreviation expansion

## In plain language

Can we recognize where an abbreviation was expanded just
by comparing the resulting words? We checked 21,275 marked
changes in two readings of the same known historical text.
For each change we verified what the edition marks and
listed every position where deleting one codepoint from the
expanded reading would reproduce the abbreviated one.

Only one change fits. Its insertion is interior and agrees
with the marked span. There are no edge cases on which to
estimate how often the surface comparison mislocates an
edit. In this edition, restoring an abbreviation typically
requires more than adding one recorded unit. For Voynich,
a separate next test can compare a shared spelling that
gains one unit with a shared spelling that replaces a unit
with two. This test concerns the possible operations,
without assigning any Voynich word a meaning.

## Counts and frozen decisions

Both readouts retain all 59,158 accepted word records, all
4,068 exclusions and 37,883 unchanged forms. The 21,275
documented changed forms come from 123 original page
events. Source chunks outside the markers are identical
and both marked forms reconstitute the archived strings.

| Changed pair disposition | Records |
|---|---:|
| Whole length difference differs from plus one | 8,929 |
| Expanded reading is one longer, no possible deletion | 12,345 |
| A single compatible deletion inside the marked span | 1 |
| Surface deletion match with an incompatible marked change | 0 |

In the supported coverage panel the page-weighted mean is
.00383% [0, .01150%]. The pooled share is 1/21,275, or
.00470%. All deletions remain below 50%. The minimum is
zero because only one page contains the qualifying case.
The frozen classification is **MINORITY**. The effect is
near zero on this recorded intervention.

The localization gate requires 100 pure marked insertions
with an apparent edge on at least 25 page events. The
sole compatible insertion is interior and unambiguous.
The actual edge denominator is zero. The edge error rate
is **UNASSESSABLE**. A zero observed edge count cannot
determine how reliable an edge would be if one were seen.

The units are literal codepoints in the edition. The
recorded changes often replace a codepoint while changing
length. This is evidence about the pairwise spelling
operations in one edited work. Other abbreviation
conventions and the physical placement or identity of
Voynich signs remain open. It supplies no decipherment or
certified intermediate breakthrough.

## Verification and closure

Both complete analyses agree byte for byte at
`ffe06ef82d1878f64492391d2d3b8cb318ac041e0a595cf520cb49ee1a9e7a99`.
The output-only verification recovers all disposition
counts, candidate position masks, coverage, deletions and
intervals. Producer 3.14 seconds, auditor 3.24 seconds,
peak below 241 MiB. Both exact E013 passes consumed and
closed at `4a5a6655a6ed0cb25c7e5b425c184ebde158d19c`.
No Voynich corpus, external source or protected data used.

[Protocol](../experiments/E2027_MARKED_INSERTION_LOCALIZATION_PROTOCOL.md) |
Closure
