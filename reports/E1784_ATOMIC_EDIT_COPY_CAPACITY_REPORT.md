
# E1784 — The same-role edit excess survives grouped written units

## In plain language

The earlier test counted a single edit in typed EVA
letters. Some EVA letter sequences can instead be
grouped into one documented atom. We kept the exact
same words, locations and word probabilities, then
changed only what counts as one edit.

The excess over exact copying is clear in both
representations. Grouped units change which words are
neighbors and increase the observed rate, but the
copy-only model still falls short. Next test whether
the same model failure occurs in a known historical text.

## Evidence and limits

Both views retain 68,600 pairs and 1,696 exact matches
in 41 groups. They share 4,813 EVA one-edit and 5,379
STA1 one-edit matches, with 4,511 matches under both
definitions, 302 EVA-only and 868 STA1-only. The
off-fold maps have no distinct-type zero-distance
collisions in the retained stock. Both archived
unit maps were checked separately at held positions.

| View and units | Observed edit rate | Copy upper at matched exact rate | Smallest excess over full and deletion panels |
| --- | ---: | ---: | ---: |
| ZL EVA | .08119391 | .04194549 | .02871532 |
| IT EVA | .08119391 | .05217268 | .01842760 |
| ZL STA1 | .10502969 | .05847928 | .03661999 |
| IT STA1 | .10502969 | .07276158 | .02231735 |

The EVA control reproduces E1775. Both grouped-unit
bounds fail in both full views and all single-group
deletions by more than .005, stable to the declared
numeric guard. This is a robust conditional observation
across two representations of the same aligned material.
It constrains the fixed-marginal pure exact-copy law
and gives no claim about the manuscript's historical
letter units, original process, language or meaning.

Byte-identical AUDIT_PASS. Both E008 derived TRAIN passes
closed. Producer 27.89 s and auditor 31.38 s, each under
100 MB. No protected, original source or outside access.
[Protocol](../experiments/E1784_ATOMIC_EDIT_COPY_CAPACITY_PROTOCOL.md)
and closure.
