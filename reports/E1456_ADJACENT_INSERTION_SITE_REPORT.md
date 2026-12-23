# Adjacent length-changing variants show no established site preference

4 November 2026. Cycle 77 block 2. E1456 frozen at `61e1075117`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

We found neighboring words that differ by one extra sign in
the longer word. For each pair we supplied the shorter spelling
and the extra sign, then considered every possible position
for inserting it. All forecasts used the same spelling
probabilities learned on other folios. We compared equal site
weights with extra weight at the edges or inside the word.

Extra edge weight improved the point estimates slightly in
both transcriptions. The uncertainty ranges crossed zero.
The comparison therefore cannot establish whether adjacent
variants favor an edge once spelling preferences are supplied.
It says nothing about which word, if either, was copied.
A different next test can ask whether these variants occur
together more often than expected from the words already
present on the line.

## Observations

| Witness | Ordinary boundaries | Length difference one | Eligible one-sign pairs | Informative (groups) | Observed edge-only / interior-only |
|---|---:|---:|---:|---:|---:|
| ZL | 5,000 | 1,658 | 108 | 108 (31) | 53 / 55 |
| IT | 12,676 | 4,344 | 271 | 264 (37) | 149 / 122 |

All possible sites were retained. None of the observed cases
had both an edge and an interior alignment. Seven IT choices
were uninformative under the fixed site-law comparison. Both
support gates passed.

Scores are equal-group bits per informative pair with paired
95% resampling intervals.

| Contrast | ZL | IT |
|---|---:|---:|
| Edge minus equal sites | .03472 [−.04247, .12607] | .00484 [−.05159, .07232] |
| Interior minus equal sites | −.06231 [−.15888, .01308] | −.03773 [−.10744, .01640] |
| Edge minus interior | .09703 [−.05541, .28490] | .04256 [−.06558, .17991] |

The audit independently checked eligibility, all candidate site
sets, the role-specific spelling probabilities and 372
informative scores. Four derived TRAIN passes closed. Full-size
serialization qualified at 3,648,271 bytes. The audit archive
used 298,112 bytes.

## Inference and next decision

The fixed site weights produced no reliable advantage. The
sample supplies the edit relation and the extra sign and
cannot establish a production process. The two transcriptions
share a manuscript, and this falls below the intermediate
breakthrough standard.

Close the site-weight comparison. Screen a distinct incidence
test on the original within-line order. Hold all words and
lengths in each line fixed and compare adjacent one-sign
length-changing pairs with reassignment among eligible slots
of identical length. A local edit-placement mechanism predicts
excess adjacency beyond that inventory. An inventory-only
account predicts no excess. Check E1287 and E1412, which
condition on the line inventory for same-length changes.
