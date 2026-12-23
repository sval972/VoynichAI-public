# E1871 - Independent edges beat middle omission from one known parent

## In plain language

An unfamiliar word might keep the two ends of a longer familiar
word and drop its middle. We compared that rule with choosing the
two ends independently from the same longer-word stock. Each end
had the same probability under both models. We also checked how
many unfamiliar spellings could be produced at all by the
one-parent rule.

Independent edges forecast better in both transcriptions, even
though the two models used the same fragment frequencies and cut
widths. About a quarter of unfamiliar endings and three tenths
of unfamiliar body words could be made by the tested omission
rule. That rules out a majority explanation from the known
fitting parents under this rule. The broader edge model still
forecast better than both, and all models missed the frequency
of possible one-parent forms in generation. Next ask whether
the stronger mixed spelling model can predict widths and words
together without receiving the final width.

## Frozen evidence

**MATCHED_PARENT_INDEPENDENT**. Both views pass support. Long
parents and cuts are available at widths of 256 ZL and 490 IT
novel finals. Scores in bits per original word with equal group
weighting and fixed 2,000 group draws.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| INDEPENDENT minus SAME, novel final | +.77555 [.32987,1.35905] | +.65451 [.41921,.94848] |
| INDEPENDENT minus BASE, novel final | +.98283 [.46124,1.56034] | +.77547 [.51544,1.06821] |
| INDEPENDENT minus EDGE, novel final | -.66458 [-1.12338,-.31537] | -.65348 [-.97392,-.35667] |
| INDEPENDENT minus SAME, novel body | +.55621 [.32094,.85404] | +.49799 [.39784,.60991] |

Both primary gains and all deletions pass against SAME and BASE.
Both all-final guards pass. The established unrestricted EDGE
model is stronger on all four listed roles or populations.
The two matched parent laws use the same eligible stock for
each cut. The broader model can draw proper edges from words
shorter than the combined output.

| Role | ZL possible / novel, equal-group range | IT possible / novel, equal-group range |
|---|---:|---:|
| Final | 65/258, .24932 [.18095,.32000] | 118/492, .22828 [.17165,.28873] |
| Body | 300/986, .33738 [.27007,.40650] | 587/1934, .32440 [.27868,.37289] |

Both pooled capacities and every group deletion stay below
half in both roles. They are maxima under the specified outside-
fold stock and cut widths. Unobserved parents and other edits
remain possible. In generation every law produces too many
novel finals with a possible same-parent path. EDGE alone
matches final novelty in both views. No joint generator passes.

## Audit and scope

Independent AUDIT_PASS, maximum difference 1.78e-15. Both
exact E008 TRAIN passes closed. No raw, historical, protected,
image or outside data. The supplied widths and accepted strict
spellings define this result. No original omission or boundary
has been authenticated. [Protocol](../experiments/E1871_SAME_PARENT_MIDDLE_OMISSION_PROTOCOL.md)
and closure.
