# E1900 - Edge signs recover many recorded breaks from unspaced lines

## In plain language

We removed every recorded space from held Voynich lines.
All models saw the same continuous string and could consider
every possible segmentation with at least three words.
One model used only learned word widths. A second also used the
two signs facing each possible break. Another used word spelling,
and a fourth combined spelling and edge signs.

The edge-sign model found the whole recorded segmentation in
about a third of ZL lines and a quarter of IT lines. The width
baseline almost never did. Adding the edge score to the spelling
model lowered the probability it gave to the recorded segmentation
in both transcriptions. The two cues may share information.
The next test will ask whether complete words learned on other
pages help recover segmentations beyond the spelling rules.

## Frozen evidence

There are 682 lines and 5,682 original words in 43 ZL groups,
and 1,575 lines and 14,251 words in 45 IT groups. The 5,000
and 12,676 internal recorded cuts match the E1893 noninitial
slot counts. The opening word was included in the continuous
string, and its true boundary and the true word count were hidden.

| Model | ZL bits per original word | IT bits per original word | ZL exact lines | IT exact lines |
|---|---:|---:|---:|---:|
| WIDTH | -2.39237 | -2.47312 | 1.61% | 0.53% |
| EDGE | -.74719 | -.87621 | 34.30% | 23.51% |
| SPELL | -1.06416 | -.99211 | 32.89% | 27.20% |
| AUG | -1.17035 | -1.10782 | 32.96% | 29.05% |

Physical groups have equal weight. Relative to WIDTH, EDGE gains
+1.64518 [1.55704,1.72320] and +1.59692 [1.50999,1.67818]
bits per original word. It also gains .32684 [.27346,.37936]
and .22984 [.18935,.27014] in exact line recovery.
SPELL also exceeds WIDTH on both endpoints and in both readings.

AUG loses to SPELL by .10619 [.06198,.14979] and .11571
[.07929,.15223] bits. It loses to EDGE by .42316 [.27282,.60892]
and .23162 [.10939,.34326]. It improves exact recovery versus
EDGE in IT only. Neither gain requirement against both comparators
holds, so the frozen outcome is **FULL_EDITORIAL_SEGMENTATION_OPEN**.

EDGE's maximum-path break precision and recall are .886 and
.878 in ZL and .870 and .868 in IT. Among positions with cut
probability of at least .90, 3,679 of 3,823 ZL and 9,261 of
9,681 IT are recorded cuts. These are editorial outcomes.
Most whole lines still have at least one error. The model is
scored conditional on the continuous string and the common
minimum of three words. The transcriptions share manuscript
material and verify no original physical boundary.

## Audit and closure

Independent AUDIT_PASS with maximum difference 3.33e-15.
Producer 97.7 seconds, auditor 108.0, both below 136 MiB.
Verified both source journals, output hashes, complete fold
partition digests and E1893 slot counts. Both TRAIN passes closed.
No protected data or natural disputed boundaries entered.
[Protocol](../experiments/E1900_FULL_EDITORIAL_SEGMENTATION_PROTOCOL.md)
and closure.
