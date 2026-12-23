# E1455 — Do shelf path contradictions persist on agreed word readings?

Cycle 77 block 1. E1452 found many zero paths even after a
legal start. E1454 bounded small additive repairs. A mismatch
confined to witness disagreements predicts a small failure
rate where the two readings match. A fixed-stock mismatch can
persist on those agreed words. E1444 used agreement to test
a different y/q forecast.

Use separate E1165 TRAIN frames and the corresponding sealed
E1452 numeric archive. Rebuild the original parsed line
eligibility, exclude f2 and f7, and verify every saved record
identity, word index, preceding terminal, target initial and
length. Verify each saved zero's state, glyph and action
against the observed prefix. Do not open the kernel or
recompute probabilities. Both parser paths must agree with
the original counts.

At shared original loci require equal line word counts.
At the same original junction index require exact equality
of both adjacent grouped words. Keep the original witness
indices. On every exact match require the two saved outcomes
to be identical, including the first-zero details or exact
positive path probability. No scoring twice for an agreed
pair. Account separately for missing eligible counterpart,
unequal line counts, and different adjacent readings.

Primary rate is first-zero failure among agreed words with
an allowed first emission. An impossible stop or continue
at the first unit still counts here. Report complete paths
and each first-failure class on the full agreed subset, with
unrepresented starts separate. Require >=400 agreed first-
allowed words and >=20 physical groups. Use equal-group rates
and 2,000 paired physical-group resamples with seed 1455000.
AGREEMENT_GAP requires the lower endpoint >.05. SMALL_GAP
requires the upper endpoint <=.05. Otherwise UNRESOLVED or
UNASSESSABLE_SUPPORT. On the same denominator report later
missing-emission failures minus stop/continue failures, and
EMISSION_DOMINANT if the mean >.025 and lower endpoint >0.
Use the E1416 near-zero rule. Original E1452 population rates
are descriptive comparisons because the subset changes.

Six derived passes, two E1165 frames and one phase-specific
E1452 archive per phase. C22/C23 and earlier exact closures
remain. No kernel, stock, PDF, raw, image, external, protected
or annotation access or nested runner. Use alternate parser,
native target lookup and bootstrap with owned join, exclusion,
count and prefix checks. Qualify the full-size output
serializer. 90 seconds and 4 MiB per archive. Preserve failures
and retire unused passes. Both witnesses share the manuscript
and can share transcription conventions and errors.
