# E1360 — Shared line-length prediction and residual word counts

4 November 2026, cycle 57 block 5. INDEPENDENT_CONDITIONAL_ADVANTAGE. Independent audit passed.

## Plain-language account

Earlier work found that allowing manuscript lines in the same group to share a tendency for high or low word counts improved the prediction of complete groups. We asked whether that advantage persists when the total number of glyphs in each line is already known.

It reversed. The shared model predicts the group's glyph lengths better, but once the models are given those lengths, the independent model predicts the word counts better in both transcriptions. The earlier win therefore supports shared structure in line extent. The specific shared word-count rule tested here goes too far when used to predict how the lines divide into words at known lengths.

The next question is whether that line-extent structure follows local line order or can be explained by group membership alone. The existing physical wrap panel remains parked after its paragraph-support gate failed.

## Scores and uncertainty

Shared minus independent, equal-group means and paired 95% group bootstrap ranges in bits per line.

| Quantity predicted | ZL | IT |
|---|---:|---:|
| Joint glyph lengths and word counts | +.319718 [.161939, .479860] | +.490599 [.337813, .643561] |
| Glyph lengths alone | +.432208 [.311595, .556536] | +.574396 [.449716, .710233] |
| Word counts given all glyph lengths | −.112489 [−.182378, −.050802] | −.083797 [−.134521, −.038357] |

Both conditional means pass the frozen independent-advantage rule. The conditional estimates are negative in 28 of 43 ZL groups and 30 of 45 IT groups. One singleton per view contributes exact zero. The pooled conditional estimates are −.082771 and −.048901 bits per line. E1360's bootstrap ranges use its own frozen seeds, so the joint ranges differ slightly from those originally reported in E1129.

## Verification and scope

E1129 uses a Gamma-Poisson word-count prior, with either one draw for the group or separate draws for each line. For each glyph length, E1358 gives the probabilities of all compatible word counts under the independent model. Integrating these probabilities against the ratio of shared to independent count laws gives the shared model's likelihood ratio for the glyph-length vector. The exact conditional score is the joint gain minus this length gain. Both rivals receive the entire glyph-length vector.

The producer used sequential negative-binomial predictions and sequential log-polynomial products. The auditor used a closed Gamma expression and balanced log-polynomial products, starting from the independently generated E1358 curves. An exhaustive two-line rational fixture and exact singleton cancellation passed in both implementations. All original E1129 group gains, fold identities, and line and glyph totals matched. The archived numeric results retain 682 ZL and 1,575 IT lines and all 88 view-specific groups. Production took 6.45 seconds and audit 11.94 seconds. All 26 numeric archive passes are closed. The freeze is `154f8a42ea`.

This result compares two particular laws in reused TRAIN material. Other kinds of word-count dependence could survive conditioning, and glyph counts are transcription units. The two views are related and the analysis does not establish a physical cause, writing system or language. This is a mechanism constraint below the intermediate-breakthrough standard.
