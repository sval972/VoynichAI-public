# E1365 — Word counts account for most marked-break shortening

4 November 2026, cycle 58 block 5. UNRESOLVED. Independent audit passed.

## Plain-language account

Final lines at marked breaks were shorter than final lines where a verified run ended without an eligible next line. We asked how much of that difference could be explained by the number of space-delimited words. For each line we predicted its glyph length from the mean of lines with the same word count in other manuscript groups. We then compared actual shortening with the shortening predicted from those counts.

The count-based prediction captured most of the difference in the supported panel. The remaining difference was about −0.79 glyphs in ZL and +1.06 in IT. Both uncertainty ranges cross zero and extend outside the preset two-glyph band. The result leaves open whether there is a remaining effect at a given word count.

This shifts the next production comparison toward whether a model can predict the counts themselves. The new test should withhold those counts and measure what the resulting lines imply for repetition.

## Results

Equal-group means and paired 95% group bootstrap ranges in glyphs. The contrasts are marked-break shortening minus gap shortening, measured from the preceding to the final line of each verified run.

| Quantity | ZL | IT |
|---|---:|---:|
| Observed difference on the supported panel | +10.693 [2.494, 18.048] | +6.987 [2.165, 11.438] |
| Count-based forecast | +11.480 [2.992, 19.861] | +5.928 [1.381, 10.121] |
| Observed minus forecast | −.788 [−4.613, 3.301] | +1.059 [−.925, 2.917] |
| Supported marked / gap endpoints | 15 / 39 | 186 / 88 |
| Supported groups | 7 | 28 |

Both support gates passed. Nine endpoint pairs fall outside the supported panel, and all 337 original matched endpoints remain recorded. E1364's original results use the larger panel and remain unchanged.

## Verification and limits

Each reference mean uses the exact word count and excludes the entire target group. The producer subtracts that group's contribution from the pooled totals. The auditor directly sums eligible lines from the other groups. They verified the original endpoint identities and the exact decomposition of the difference into forecast and residual. The four numeric archive passes are closed under freeze `db5409ed45`.

The analysis supplies the observed counts and uses related TRAIN transcriptions. The categories can reflect transcription judgments, eligibility and page structure. The result leaves the causal stopping rule, physical extent and language unresolved. It falls below the intermediate-breakthrough standard.
