# E1899 - Recovering deliberately removed spaces in Voynich transcriptions

## Decision

E1898 detects deliberate space removal in a known historical
edition with one unseen source word, while its joint cut precision
varies across forms. Test whether the same fixed instrument works
on held manuscript TRAIN transcriptions. E1876 diagnoses given
cut positions with separate and joint edge signs. Here the score
gets neither the identity of the altered string nor its cut.
A positive result would validate recovery of deliberately removed
editorial spaces for this task. A negative or mixed result would
limit a later diagnostic on natural transcription disagreements.

## Scope and cohort

One producer pass and one auditor pass of the exact E008 derived
TRAIN archive, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history returns UNKNOWN. Reconcile with E008,
E1860, E1876, E1888–95 and E1898. Prior phases stay closed.
No historical, protected, raw or outside input, images or
recovery retry. Both strict EVA witnesses stay separate.
Keep the same eligible noninitial slots and held physical
group folds as E1893–95. Fit the same model separately in each
witness and only on fitting groups. Score original line
consecutive pairs, keeping index checks. Opening words are
outside this projection and its fit inventory.

Reuse the E1898 matching and comparison unchanged. Join two
consecutive original noninitial words with exactly one piece
unseen in fitted strict noninitial slots, and match a held
intact word on the same page, same literal width and same
number of eligible cuts into two familiar words. Require the
complete string to be unseen, all signs representable and
at least two possible cut widths. True cut widths must be
supported. Exclude conflicting forms, keep distinct forms
per arm in a stratum and match using the fixed hash ordering.
The held scoring input includes only the candidate strings.

## Forecasts and frozen outcome

Use E1898's FUSE, SPELL and MIX conditional at a given width
and the same one-cut prior from independent fitted word widths.
FUSE uses complete fitted words for pieces, SPELL uses the
complete spelling law for two independent pieces, and MIX
blends those at half. Blend each segmentation law at half
with the common intact spelling law for assignment. There is
no calibration to the manuscript interventions. Report the
known cut's joint probability with the correct assignment.
FUSE has zero support at the true cut. For high-confidence
acceptance require a unique cut, with both assignment and cut
at least .8. Any confidently selected intact word is an error.

Weight physical groups equally and assignments within each
group equally. Require at least 25 groups and 200 matches in
each witness. Use 2,000 group draws, all one-group deletions
and seeds 1899000 and 1899100 plus contrast offsets. Detection
requires gain over blind and FUSE above .025 bits at the
point and each deletion, positive group ranges and accuracy
above .55 in both witnesses. Joint localization additionally
requires at least 100 accepted cases and at least 90% correct
assignment and cut in both witnesses. These are E1898's
numerical thresholds. Report support and missed criteria.

The exercise deliberately creates each missing break from a
recorded editorial space. It neither adjudicates any existing
disagreement nor authenticates word meanings or physical
spaces. Distinguish generalization on this test from pristine
confirmation. These TRAIN views share manuscript material.

Check original indices, matched width and support, wrong
confident choices and both full-size invented paths before
native intake. Expect under 90 seconds per phase, hard 300
seconds, 512 MiB and 16 MiB. Checkpoint each fold and preserve
original failures.
