# E1324 — Broad position explains much of the spelling gain on reused leaves

4 November 2026. Cycle 50 block 4. Freeze `1309fdcd89`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We tested whether giving each profile class different sign weights at
broad word positions helps on previously evaluated leaves. We carried over
the exact four sets of weights learned in E1323, and gave all three
models the same word lengths. The full model can also change which signs
it favors according to the precise neighboring signs.

Broad position improved spelling prediction over constant weights in both
transcriptions. It recovered about four fifths of the original equal-group
gain in ZL and about three fifths in IT. The detailed context model still
led on average, but the ZL uncertainty range crossed zero. In ZL the two
models were nearly tied when every observed sign got equal weight. The
test therefore leaves the remaining benefit of detailed context unresolved
under the preset two-witness rule.

This carries a partial explanation from TRAIN to the reused leaves without
refitting. The witnesses describe the same manuscript and these groups
have prior exposure. The score shares describe the tested models, and the
experiment cannot identify historical causes or a reading. It meets no
intermediate breakthrough standard.

Next test on TRAIN whether detailed context is more predictive when it is
used to begin words or when it is used after a word has begun. That would
localize the remaining model difference without changing the fitted weights.

## Frozen results

All scores are bits per observed tail glyph with exact word lengths supplied.
The primary mean weights the 17 physical groups equally per witness.

| Contrast | ZL mean and 95% group-resampling range | IT mean and 95% group-resampling range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Full context over broad roles | .013140 [−.001723, .029478] | .031502 [.017893, .044549] | −.000572 / .009180 |
| Broad roles over constant weights | .049665 [.029170, .071091] | .043761 [.029420, .058740] | .023106 / .017868 |
| Full context over constant weights | .062805 [.035608, .091217] | .075264 [.048716, .100449] | .022534 / .027048 |

Seven ZL groups and two IT groups favored broad roles over full context.
Two ZL groups and one IT group favored constant weights over broad roles.
The joint FULL minus ROLE means were .012743 and .032201. The length-only
means were −.000397 and .000699. The original E1322 joint and conditional
means were reproduced. All 307/702 lines, 10,962/26,562 tail signs and
17 groups per witness passed support.

## Verification and closure

The phase-specific E1323 archives supplied the same fitted weights. The
audit independently checked their margins and recomputed the spelling,
length and mixture probabilities. One fit and one class are latent for
each group. Original Gamma word-count mass stays inside each fit term
before conditioning. The first word remains completely integrated.
Twenty-seven source-free tests passed. The producer took 105.13 seconds,
and the auditor 74.82 seconds. The compressed aggregates occupy
1,020,022 bytes and retain no spellings or individual length vectors.

Four exact standing VAL ledger passes, two TRAIN bundle passes and two
phase-specific TRAIN numeric archive passes are closed. Source identities,
all groups, prior failures and exposure history remain separate. Unused
role and y fields are incidentally decoded. No raw source, image, STA,
f57, f7, other VAL, FINAL, provider TEST, or external access was used.

Latest account measurement is 47% used and 53% remaining weekly.
The secondary limit was unavailable.
