# E1334 — Predict adjacent repeats with exact word lengths supplied

4 November 2026. Cycle 52 block 4. Prospective TRAIN comparison.

E1331 favored detailed sign choice over detailed stopping in point
estimates, while the two-witness result stayed unresolved. Ask a
different question. Does either local spelling law reproduce adjacent
word recurrence after the exact lengths remove the opportunity to
explain repeats by length alone? E1206 supplied or integrated counts
and summed complete spellings. E1211 supplied prefixes and compared
lexical reuse laws. Here the whole tail length vector is supplied,
and the frozen E1331 factors compete without a word-reuse parameter.
Do not retry E1333 or fit another sign adjustment. Defer validation
and new lexical models until this existing baseline is measured.

## Frozen observation and decision

Rebuild the exact E1329 GLOBAL and FULL counts, original priors and saved
ROLE weights and E1331 CHOICE, STOPPING and ROLE laws. No new fit. Match
both transcriptions at all 679 held-out TRAIN lines in 43 groups.
Predict whether each tail word after the first visible tail word equals
the preceding word. The first original word remains latent. All tail word
lengths and original K are given. At a prediction, provide only the
actual visible prefix through the previous word. Use the line marginal
of the shared class model, updating its original A/B weights with the
current length vector and prefix. Other line spellings are withheld.
Sum over every current and later spelling consistent with lengths.
The numerator fixes the target word to the preceding spelling. Unequal
lengths force zero. Keep all pairs and check at least 100 equal-length
opportunities across at least ten groups in each witness before scoring.

Use backward suffix acceptance with an independent recurrence, exact
observed-prefix products, and stable class integration. Reproduce
the original shape normalizer with the established forward or backward
path. Compare observed minus expected repeat counts per line, with
equal group weight. Primary CHOICE shortfall requires both means above
.01 repeat per line and both lower limits above zero. A surplus uses
the mirror rule. Both intervals within ±.01 means calibration at this
resolution. Otherwise unresolved. Also report the same estimates for
STOPPING and ROLE and paired expected-count differences. Use 2,000
paired PCG64 draws, seeds 1334000 and 1334001, central linear 95% ranges.
Report pooled observed/expected counts and retain all negative groups.
These are conditional mean forecasts, not an unrestricted generator
test or proof of copying or word meaning.

## Sources and limits

Six exact SHA histories were unknown in bounded index coverage. Manual
reconciliation uses E1165/E1151, E1317 and E1329 prior-use records.
Each phase may read both E1165 TRAIN frames, E1151 bundle and its
corresponding E1317 and E1329 archives once. No raw or protected material,
original annotation source, images, network or nested verification.
Source-free qualification includes exhaustive enumeration and mixtures.
Local CPU, two to five minutes expected per phase, 480-second and
32 MiB caps. Preserve original failures and retire unused reads. Store
aggregate group counts and forecasts only.
