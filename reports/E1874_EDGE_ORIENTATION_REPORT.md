# E1874 - Usual fragment orientation improves body-word forecasts

## In plain language

We asked whether a fragment taken from the beginning or ending
of a familiar word keeps that position when it is reused.
All models drew from the same words at the same cut widths.
One used a beginning on the left and an ending on the right.
Another swapped those roles. A third pooled the two sources.

The usual orientation forecast unfamiliar body words better
than either control in both transcriptions. It beat the swapped
model at line endings too, but there it did not reliably beat
the pool. The usual model generated too many unfamiliar endings
that could be made only in that orientation. Next compare the
sign association at the proposed join with the association
inside a word and across a recorded space.

## Frozen evidence

**EDGE_ORIENTATION_OPEN_NORMAL**. Both role gates pass in both
witnesses. The novel-final counts are 258 ZL and 492 IT. The
novel-body counts are 986 and 1,934. Scores are bits per novel
word with equal physical-group means and 2,000 group resamples.

| Role and contrast | ZL [range] | IT [range] |
|---|---:|---:|
| Body NORMAL minus BASE | +1.85447 [1.50188,2.25271] | +1.20573 [1.01388,1.39812] |
| Body NORMAL minus SWAP | +1.77157 [1.43490,2.15745] | +1.08370 [.91182,1.27502] |
| Body NORMAL minus POOL | +.50872 [.30666,.71651] | +.22918 [.12900,.32060] |
| Final NORMAL minus BASE | +1.64742 [.97783,2.46295] | +1.42894 [1.07800,1.82373] |
| Final NORMAL minus SWAP | +1.41706 [.73234,2.21482] | +.98593 [.60585,1.37587] |
| Final NORMAL minus POOL | +.11252 [-.33219,.50586] | +.00584 [-.22843,.20746] |

The body winner passes all deletions and both all-body guards.
NORMAL also has positive all-final score gains against BASE and
SWAP. Neither novel-final range against POOL excludes zero.

| Witness | Novel final observed / NORMAL median | Normal-only among novel observed / median | Swapped-only among novel observed / median |
|---|---:|---:|---:|
| ZL | .38458 / .37927 | .57584 / .72484 | .01499 / .00202 |
| IT | .31138 / .29660 | .47145 / .68216 | .01883 / .00116 |

NORMAL matches novelty in both. Both normal-only rates miss.
The swapped-only rate passes ZL and misses IT. No model passes
the three checks jointly in both witnesses. Exclusive support
is a property of the specified fitting stocks and widths.
It cannot identify an actual cut.

## Audit and scope

Independent AUDIT_PASS at maximum difference 1.78e-15. Producer
30.2 seconds and auditor 37.5. Both exact E008 TRAIN passes
closed. The design was fixed before any E1873 reused intake.
No protected, raw, historical, image or outside input. No
original boundary or language established.
[Protocol](../experiments/E1874_EDGE_ORIENTATION_PROTOCOL.md)
and closure.
