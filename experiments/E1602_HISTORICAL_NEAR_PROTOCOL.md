_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1602 — Same versus distinct expanded forms behind induced one-edit pairs

This is a known-source calibration complementary to E1599 and E1601.
The actual expanded and written forms are both available at each historical
word position. A same-form orthographic account predicts that most newly
written one-edit relations join two occurrences of one expanded spelling.
A cross-form compression account predicts that most join distinct expanded
spellings formerly more than one edit apart. A mixed or imprecise result
preserves both as plausible contributors in this source. Neither claim
supplies a Voynich expansion, a native family label or a language.

## Sources and scope

One read per phase of each pinned E013 derived aligned-record and conservative
run archive. E1251/E1265 used the same historical identities for different
questions. Two digest histories are UNKNOWN_IN_INDEX_COVERAGE, reconciled
by E013, E1251/E1265 and the E1581 original failure receipt. E1581's exact
repeat incidence, net repeat change, placement law and its four closed
passes remain closed. The new endpoint is one-edit relationships. Preserve
the 59,158 selected words, 21,275 changed and 37,883 unchanged, all 4,068
exclusions, 11,347 runs and 123 page events. Preserve source spelling
exactly and reconstruct both readings from linked marked spans and unchanged
Johansson, Menota, CC BY-SA 4.0. Do not open any original edition, XML,
images, external resources, protected input or Voynich text.

## Paired event and decision

Consider every unordered word-position pair inside one original conservative
run, including adjacent and separated pairs. Distance in each reading is
zero, exactly one Levenshtein edit, or at least two, on unchanged Unicode
codepoints. Retain all transitions involving an exactly-one reading and the
number of changed words in the pair. Pool all other pairs together, with
coverage and number of changed words. This prevents deriving the old
repeat incidence or placement endpoints. Keep original run and reading
identity digests and all original exclusion identities. Reproduce 47,811
adjacent opportunities.

A newly written near pair has distance one in the written form and zero
or at least two in the expanded form. The first category is SAME_EXPANSION.
The second is DISTINCT_EXPANSIONS. At least one position has a linked
edit. The primary measure is the mean across page events of the fraction
of induced pairs in SAME_EXPANSION. Require at least 100 such induced
pairs in 15 pages before the contrast. Report the exact conditional mean
and 2,000 fixed page resamples at seed 1602000. If the lower central 95%
endpoint exceeds .5, classify as mainly SAME_EXPANSION. If the upper
endpoint is below .5, classify as mainly DISTINCT_EXPANSIONS. Else
unresolved. Adjacent and separated counts and page ranges are descriptive
at seeds 1602001 and 1602002. None substitutes for the all-pair result.
Retain unchanged, stable one-edit and disappearing-one-edit controls.
These are particular scholarly readings and page clusters in one edition.
Codepoints are not independently established signs. The result tests
one graphic intervention holding underlying text and ordering fixed,
with no transport, decipherment or inference about historical cause.

## Verification and stopping

Use actual multi-record compressed JSON Lines intake in both phases,
with separate read routines from E1581's JSON framing path. Reuse E1265's
paired interpretation after raw JSON Lines framing. Test both induced
classes, preserved exclusions and untouched Unicode on owned fixtures.
Producer and auditor use independent distance and pair iteration.
Expected under a minute per phase, hard 180 seconds, 512 MiB, 192 MiB
decoded per source, 16 MiB result and 4 MiB progress. Close four new
derived historical passes after execution. On failure preserve the first
partial, retire unused passes and never rerun.
