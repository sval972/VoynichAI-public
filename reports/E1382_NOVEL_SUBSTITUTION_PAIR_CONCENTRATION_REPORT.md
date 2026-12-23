# E1382 — Same-line concentration of previously unpaired relatives

## Plain-language account

Do words that differ by one written character appear together on the same line
only because familiar pairs recur? We divided the pairs according to whether
the two words had appeared together elsewhere in the fitting groups. We then
compared the number of pairs found on a line with the number expected from each
group's supply of words of the same length.

Both transcriptions show an overall excess of one-character relatives on the
same line. For pairs whose words were individually familiar but had never
appeared together in the fitting groups, IT showed an excess and ZL was
inconclusive. The joint result remains unresolved. The two transcriptions
offer different sets of usable word pairs, so a next test should compare them
on matched lines with identical group weights and separate spelling histories.
This test establishes neither a reading nor a cause for the clustering.

## Registered comparison and outcome

The exact E1165 TRAIN frames provided 2,257 line records and 3,511 ZL or 9,380
IT unordered, equal-length tail-slot pairs. Each evaluation group supplied its
own exact reference, based on two distinct occurrences at the same length.
The reference includes the evaluated line. Fitting co-occurrence and word-type
histories excluded the evaluation fold and were kept separate by witness.
Effects are equally weighted by group, per 1,000 same-length tail-slot pairs.
Ranges use the frozen 2,000 group resamples.

| Off-fold pair class | ZL excess [range] | IT excess [range] |
| --- | ---: | ---: |
| Previously seen together | 11.230930 [0.408851, 26.174017] | 9.380221 [-0.425694, 20.056460] |
| Previously unpaired, both types seen | -1.323298 [-9.978022, 7.510631] | 8.487580 [1.163148, 17.841598] |
| At least one unfamiliar type | 6.083969 [-0.124754, 12.939508] | 0.707505 [-2.625039, 3.872552] |
| Total | 15.991601 [1.036859, 31.867504] | 18.575305 [6.663150, 30.908093] |

The support gate passed in both views, with 37 ZL and 43 IT groups with positive
expectations for previously unpaired relatives. The corresponding pooled counts
were 112 observed versus 89.614581 expected and 223 versus 188.428266. The
different sign of the ZL pooled and primary results reflects the weighting of
the groups. The frozen rule requires both primary estimates to exceed 5 and
both lower limits to exceed zero. The outcome is `UNRESOLVED`. Off-fold novelty
allows same-group reuse, and the comparison supplies no chronology. The two
transcriptions witness overlapping manuscript evidence.

## Verification and closure

The producer counted slot pairs by word-type multiplicities. The auditor
checked observed pairs directly and independently rebuilt related alternatives
and off-fold histories. `AUDIT_PASS`. All four passes on the two fixed TRAIN
frames were consumed and closed. Results and source receipts are retained in
`results/E1382/`, with closure in `data/metadata/E1382_exposure_and_closure.json`.
No spellings are included in the result ledgers.
