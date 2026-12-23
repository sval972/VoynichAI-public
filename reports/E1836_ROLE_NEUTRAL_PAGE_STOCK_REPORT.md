# E1836 — Role-specific page stocks closely match cross-role recurrence

## In plain language

We gave both references the actual words on a page and
kept their possible positions fixed by both word widths
and the spelling class. One reference moved words freely
between line roles at matched positions. The other kept
the vocabulary available to each role and changed only
where its words appeared.

The actual number of cross-role repeats was a little lower
than the first reference expected. This did not meet the
frozen joint rule. The second reference came closer, with
all four uncertainty ranges within the preset tolerance.
It receives the actual role inventories as input. Next
test whether those inventories can be predicted on held
groups, and whether the predicted assignments reproduce
the cross-line recurrence rate.

## Frozen evidence

**UNRESOLVED_PAGE_ROLE_ALLOCATION**. Every panel passes
support. ZL supplies 81,011 cross-role pairs with 746
matches in 42 groups, 31 mobile. IT supplies 496,732 pairs
and 4,118 matches in 44 groups, 43 mobile. Both readings
give identical point estimates in their two unit maps.

| Reading | Observed − PAGE | ROLE − PAGE | Observed − ROLE |
| --- | ---: | ---: | ---: |
| ZL | −.002094 | −.001895 | −.000200 |
| IT | −.001140 | −.001003 | −.000137 |

The smallest absolute ZL PAGE deletion gap is .001739,
short of .002. IT's PAGE ranges lie inside ±.002. The
widest ROLE range in ZL is [−.000485,+.000012] and in IT
[−.000489,+.000171]. Both ROLE deletion ranges stay within
the preset margin. The role-inventory shift accounts for
most of the point difference as an exact decomposition.
The formal role-inventory criterion also requires a joint
PAGE shift, which misses. Supplying the role vocabulary
does not explain why those words occupy those positions.
No physical role, language or meaning follows.

## Audit and closure

**AUDIT_PASS**, maximum delta 8.67e−19. Producer 7.03
seconds and auditor 13.99 seconds, under 100 MB. Both
exact E008 TRAIN passes closed. No protected result or
input entered design, fitting or scoring. No raw, images
or outside access. Freeze
`4ce6c6b6c4f1f7385f5752494ecf88952ef00ad4`.
[Protocol](../experiments/E1836_ROLE_NEUTRAL_PAGE_STOCK_PROTOCOL.md)
and closure.
