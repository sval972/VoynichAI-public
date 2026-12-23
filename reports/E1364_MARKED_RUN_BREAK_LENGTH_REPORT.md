# E1364 — Marked breaks have more final-line shortening

4 November 2026, cycle 58 block 4. MARKED_SHORTENING. Independent audit passed.

## Plain-language account

The ends of verified runs accounted for much of the neighboring-line length effect in earlier tests. We asked whether the final line is especially short when the transcription documents a paragraph break, compared with when a run ends because it has no eligible next line. For each run we measured the drop in glyph count from the preceding line to the final line, then compared the two kinds of break within the same manuscript group.

Final lines shortened in both categories. The drop was about 11 glyphs greater at marked breaks in ZL and 6.5 glyphs greater in IT. Both views pass the preset criterion. ZL has only 16 marked endpoints across eight matched groups, so the strength of the evidence differs between views.

The result makes documented boundary roles relevant to models of line extent. Next test whether this extra shortening can be explained by fewer space-delimited words, or whether marked endpoints also have shorter lines at the same word count.

## Results

Equal-group means and paired 95% group bootstrap ranges, in glyphs lost from the preceding line to the final line. Both category means use only groups with both kinds of endpoint.

| Measure | ZL | IT |
|---|---:|---:|
| Marked break | 19.775 [14.125, 24.751] | 16.780 [13.311, 19.968] |
| Gap in eligibility | 8.857 [4.243, 15.461] | 10.276 [7.586, 13.376] |
| Marked minus gap | +10.918 [3.975, 17.500] | +6.504 [2.049, 10.628] |
| Matched marked / gap endpoints | 16 / 45 | 187 / 89 |
| Matched groups | 8 | 29 |

One ZL and nine IT groups have a negative contrast. All 151 ZL and 310 IT linked endpoints and 305 ZL and 52 IT singleton runs remain in the ledgers. Singleton runs provide no preceding line.

## Verification and limits

E1108 records a paragraph boundary when a marker occurs at the end of the current line or the beginning of the verified next line. The recorded reason does not distinguish those cases. A gap can also be a true paragraph end, and transcribers may have used shortening as a cue to place a marker. These are linked observations within related TRAIN transcriptions. They do not establish a causal effect of paragraph structure, physical ink widths, or word meaning.

The producer checked every original link by its successor. The auditor reconstructed the predecessor map and independently computed the within-group means and bootstrap ranges. All 2,257 original line identities are accounted for, and six numeric and boundary-eligibility archive passes are closed under freeze `740601b8ba`. This is an intermediate constraint on line extent, below the breakthrough standard.
