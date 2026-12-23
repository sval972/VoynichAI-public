# Shelf path failures persist on exactly agreed word readings

4 November 2026. Cycle 77 block 1. E1455 frozen at `691c438d7b`.
AGREEMENT_GAP, EMISSION_DOMINANT, AUDIT_PASS.

## Plain-language account

We checked whether failures of Izumo's published shelf came
mainly from words the two transcriptions record differently.
We kept only junctions where both transcriptions give the
same complete word on each side, at the same position in a
line with the same word count. For each junction we compared
the two saved path results and counted the shared case once.

Among words with an allowed first sign, the group-weighted
failure rate was 49.1%. Most first failures came from a
missing later sign. The earlier rate was close to 50% in
each full witness population. Transcription disagreement
therefore cannot account for the failures on these agreed
readings. Shared transcription errors and the choice of how
to group signs still matter.

## Observations

The exact match retained 3,802 junctions at 564 loci. Each
pair had identical saved status and first-zero detail, or
identical exact positive path probability.

| Classification | Agreed junctions |
|---|---:|
| Missing start address | 33 |
| First sign forbidden | 446 |
| Later sign forbidden | 1,708 |
| Stop forbidden | 125 |
| Continue forbidden | 90 |
| Complete positive path | 1,400 |

The 3,323 first-sign-allowed words covered 42 physical groups.
The equal-group failure rate was **.49051** with a 95%
resampling interval **[.44162, .53700]**. The pooled rate was
.57869. Later-emission failures minus stop and continue
failures, on the same denominator and with equal group
weights, was **.32348 [.26039, .38242]**. Both registered
conditions passed.

| Reason parsed junction was not paired | ZL | IT |
|---|---:|---:|
| No eligible counterpart | 123 | 6,922 |
| Different line word counts | 706 | 756 |
| Different adjacent readings | 286 | 286 |

All original E1452 parsed identities and classifications were
verified against the separate frames. The audit used alternate
parsing, identity lookup and group resampling. Known fit groups
f2 and f7 stayed excluded. Six derived passes closed. No
kernel, inventory, PDF, image or protected data was opened.

## Inference and next decision

The incompatibility of the frozen stock survives exact
agreement on the observed neighboring words. This is one
shared manuscript subset and supplies no independent
paleographic confirmation. It narrows an explanation based
on transcription disagreement alone, without establishing a
historical mechanism or an intermediate breakthrough.

Close this stock lane. Screen a distinct word-formation
comparison on eligible TRAIN. In adjacent words related by
exactly one insertion or deletion, test whether the change
favors a word edge beyond the expected preference of a
shared spelling law. Match the two candidate lengths and
the extra sign, preserving multiple valid edit sites.
Compare a frozen edge-favoring operation with uniform sites
under the same word-form weights. Check E1159's general edit
model, E1284's same-length substitution placement and earlier
prefix and suffix scopes for duplication before registration.
No causal copying direction follows from an undirected pair.
