# E1769 — Do disjoint copies repeat the spellings their word law predicts?

## In plain language

A model can get the number of repeats right while repeating the
wrong words. We ranked every familiar word by how probable it
was on other physical groups. Then we checked how probable the
words that actually repeated were. We let the copy model choose
the number of links in every page cell, subject to the available
slots and the observed total repeat rate.

The full data fit within tolerance in both transcriptions.
Removing one physical group, f36, makes the repeated words too
unusual under the model in both views. The frozen rule required
a failure in the full views and every deletion. The result is
unresolved. We will next ask whether the earlier independent
anchor obstruction survives when its weights may vary by page,
role and spelling class.

## Evidence and limits

The 41 aligned physical groups have 68,600 eligible pairs and
1,696 matches. The equal-group pair rate is .02959228. Rank
is measured on a probability-mass scale from zero to one.

| View | Observed rank | Rank under independent words | Matched disjoint-copy bounds | Rank without f36 | Bounds without f36 |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | .59783 | .77284 | [.59076, .61013] | .52930 | [.60558, .62960] |
| IT | .60332 | .77649 | [.61180, .63610] | .54092 | [.63014, .65959] |

The IT full estimate lies .00849 below its lower point bound.
That is within the .05 tolerance. Each view has 41 open panels
and one failure, the f36 deletion. Its below-bound differences
are .07628 and .08921. No subgroup rescue was used. The f36
influence qualifies the overall result and does not identify a
cause or show that the group is erroneous. The relative ranks
depend on fixed off-fold marginal laws. Copy activation may be
word-dependent or interact with those marginals in other ways.

The exact arithmetic producer and auditor outputs are
byte-identical. Both E008 derived TRAIN passes are closed.
Producer 23.93 s and auditor 25.78 s, under 116 MB. No
protected or other source access.
[Protocol](../experiments/E1769_COPY_REPEAT_RANK_PROTOCOL.md)
and closure.
