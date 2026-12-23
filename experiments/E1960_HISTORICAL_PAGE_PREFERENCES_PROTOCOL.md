_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1960 - Page spelling preferences in paired historical forms

## Question

E1955 and E1959 found that spelling evidence from other lines of the same
Voynich page can improve prediction among familiar forms. Is this signature
available in a known manuscript? Does explicit abbreviation expansion weaken
or strengthen it when the very same source positions are compared?
E013 established the paired intervention. E1940 compared midpoint totals and
repeat rates rather than spellings forecast from separate lines. This new
contrast distinguishes page-related spelling information common to both
editions from information measurably altered by marked expansion. The study
does not compare effect sizes directly across manuscripts.

## Source and limits

`data/processed/E013/v1/aligned_records.jsonl.gz`, SHA256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
The pre-registration SHA lookup returned UNKNOWN_IN_INDEX_COVERAGE.
Manual reconciliation identifies the E013 report, E1774's historical
projection and E1940's protocol, closure and paired use. The editions share
positions and are dependent. This is a new analysis of an exposed archive.
Historical passes stay closed. The new scope permits one producer pass and
one auditor pass, at the registered digest, with no retry or backfill.
Voynich, validation, test, images, public retrieval and raw edition files are
outside scope. Record all dispositions, original page events and source hash.

## Frozen comparison

Use the E1774 marker projection and preserve unchanged outside chunks,
Unicode codepoints and original page-event folds. Drop the first original
record of each line and use positions of width 5–12 in both forms. Fit each
form outside the held page's fold. Split the eligible line events alternately
in first retained source order, requiring two distinct lines on each side.
Each side donates words to the other in turn. Order here is an archive
index and the positions receive no physical last/interior labels.

Test the same record identities jointly familiar in the two off-fold
vocabularies. Donors follow the same explicit restriction. Reveal target
width and one true half. JOIN assigns probability among known complete
words with that fixed half and width, using the off-fold moving-half
stock with one unit of total uniform mass and strength-20 boundary
association odds. OTHER_PAGE and SAME_PAGE add the eligible word frequencies
from off-fold pages or other lines of the same page, respectively, with
identical mixing weight m/(20+m), where m is the local donor count in the
width/half cell. This count can differ between renderings. Score the true
moving half in the two orientations. Target release exposes paired
familiarity, a true half and width. Record identity digests by held side.

Require at least 200 positions and 25 native page events with different local
and comparison empirical distributions in every form and orientation.
Report equal-page mean bits per paired familiar slot, all leave-one-page
means and a 2,000-draw fixed-seed page bootstrap. E1938's interval routine
applies a .02-bit practical window. For evidence of local gain require SAME_PAGE
over both controls beyond +.02 at the point and every deletion with lower
bootstrap bound above zero. Assess abbreviated minus expanded SAME_PAGE over
OTHER_PAGE with the same paired practical window and page units. Both
orientations must agree on an expansion effect. A stable local gain requires
all four local advantages and paired equivalence in both orientations.
Otherwise the inference stays open. Insufficient support stops comparisons.

## Execution and interpretation

The producer and auditor each have a five-minute local single-process bound,
a 512 MiB memory ceiling, page checkpoints and a 4 MiB per-output cap.
Before native access require both invented paths to agree and recover
planted page preferences. Preserve partials and retire unused passes if
native execution fails. Score gains can come from vocabulary concentration,
spelling habits, abbreviation practice or their combination. A shared gain
would show the signature can occur in known writing. A rendering-specific
shift would make marked expansion relevant to calibration for this control.
Neither outcome determines the Voynich production process.
