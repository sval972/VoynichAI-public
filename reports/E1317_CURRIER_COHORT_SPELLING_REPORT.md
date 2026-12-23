# E1317 — Currier cohorts recover most of the conditional spelling gain

4 November 2026. Cycle 49 block 2. Freeze `c6f360aca1`.
Outcome `UNRESOLVED` for the residual comparison. Independent
`AUDIT_PASS`.

## Plain-language account

An earlier test favored one spelling profile per leaf over one
profile for a batch of leaves, even when both models knew all
word lengths. We asked whether a batch could share a profile
among leaves with the same recorded Currier annotation. The
annotation decided which leaves could share a profile. The model
still had to predict the spellings by considering both profiles.
Leaves with uncertain or mixed annotations kept individual
profiles.

Grouping by annotation recovered most of the earlier gain.
Compared with one profile for the whole batch, it improved
prediction by .316 bits per word in ZL and .305 in IT. Separate
leaf profiles added point gains of .008 and .018 bits per word,
respectively. The ranges leave room for a gain above the
prespecified .01-bit margin, so the test establishes neither
an additional leaf effect nor sufficiency at that margin.

The annotations and the fitted profiles share a provenance.
This comparison shows how much of a predictive gain can be
recovered using that partition. It leaves historical causes,
language, and meaning open and meets no intermediate-breakthrough
standard. The next test should ask whether the same word lengths
can supply a useful partition without reading the annotations.

## Frozen evidence

| EVA view | Known A / B | Uncertain singleton groups | Groups in known shared cells | Folds with shared cells |
| --- | ---: | ---: | ---: | ---: |
| ZL | 24 / 15 | 4 | 39 | 5 |
| IT | 26 / 16 | 3 | 42 | 5 |

| Contrast, bits per noninitial word | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| LEAF minus ANNOTATED | +.00818 [−.00499, +.03099] | +.01817 [−.00305, +.05477] |
| ANNOTATED minus COMMON | +.31566 [+.19228, +.41413] | +.30479 [+.17505, +.39352] |
| LEAF minus COMMON | +.32384 [+.22010, +.41443] | +.32296 [+.21559, +.39420] |

Both views passed the support gate. The final row reproduces
the E1316 point gains. Its ranges differ because resampling
here preserves the size of each annotation cell. All 2,257
lines and 88 witness-specific groups remain. Singleton groups
contribute exactly zero to the residual comparison. The
spelling laws condition on exact word lengths and use the
original held-out group folds without refitting.

Fourteen checks and both preflights passed. Producer 7.50
seconds and audit 6.89 seconds. The two output digests agree.
Four archived TRAIN file passes closed. See [the protocol](../experiments/E1317_CURRIER_COHORT_SPELLING_PROTOCOL.md)
and the exposure and closure record.
