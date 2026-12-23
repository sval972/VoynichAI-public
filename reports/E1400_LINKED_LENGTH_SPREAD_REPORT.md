# E1400 — Neighboring lines show little residual similarity in word-length spread

Cycle 65 block 5. `SMALL_RESIDUAL`. Independent audit passed.

## Plain-language account

Two lines can use the same number of words and glyphs while distributing those
glyphs differently. One might use words of similar lengths while the other
mixes short and long words. We adjusted for the two counts and compared the
spread of word lengths on neighboring lines. The reference shuffles the lines
inside each verified run while keeping the first and last lines in place.

In both transcriptions, the difference from the reference was small. The
estimate was slightly positive in ZL and slightly negative in IT. Both
uncertainty ranges fit inside the registered small-effect margin. This bounds
one kind of local persistence. The next cycle can test whether the overall
mix of word lengths differs between Currier cohorts at the same two counts.

## Frozen evidence

The adjustment uses the conditional mean and variance of the sum of squared
word lengths, under an independent length law fitted on other groups. The
comparison preserves actual line scores. Both views passed the support gate.
All 226 ZL and 1,213 IT links remained. Of those, 66 and 999 links were in
segments with at least two different interior scores, across 12 and 38
groups. No line had a deterministic conditional spread.

| Contrast per link in standardized spread units | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Full shuffle minus actual | +.016322 [-.022625, .059298] | -.011182 [-.047247, .022725] |
| Change from fixing endpoints | +.007072 [-.023409, .038619] | -.004255 [-.032190, .024813] |
| Endpoint-fixed shuffle minus actual | +.009250 [-.004137, .030570] | -.006928 [-.047115, .027658] |
| Interior-link contribution to the endpoint-fixed contrast | +.004071 [-.000357, .010665] | -.000970 [-.022182, .019231] |

Both primary ranges are contained in [-.15,.15]. The inference is limited
to the registered standardized spread and reference. The unequal mobile
support limits a direct comparison of the two estimates. The result does
not establish the adequacy of the independent length law, decide broader
spelling-profile persistence, or meet an intermediate-breakthrough standard.

## Verification and closure

Producer and auditor independently calculated the conditional moments and
matched all rounded scores. They reconciled each line's identity and total
glyph count with the geometry archive and verified the exact endpoint-fixed
contrast. All 2,257 line identities and 1,439 links remain. Four phase-specific
numeric archive passes closed under `954e038092`.
