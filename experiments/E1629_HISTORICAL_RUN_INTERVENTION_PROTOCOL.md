_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1629 — Test literal run distortion under a known abbreviation intervention

## Exact historical source and measurements

Use only the exact E013 derived aligned-record JSON Lines archive
once per phase. Its checksum lookup returned UNKNOWN_IN_INDEX_COVERAGE.
E013, E1265 and E1602 identify this record version and earlier closed
passes. Use no raw historical edition, old run archive, manuscript

Keep all 59,158 accepted same-position words and all 4,068 original
exclusions, source identities, editorial classes and order. Rebuild
the abbreviated facs and expanded dipl forms from the identical
outside chunks and recorded nonempty marked spans. Verify the
source form and exact span offsets independently. Count every
maximal contiguous equal alphabetic Unicode codepoint within each
word. No normalization, case folding, transliteration, guessed
letters or merging across words. Include case, diacritics and
ligatures as the recorded codepoints. Combining marks can break
runs. Record whether each alphabetic run lies within, overlaps
or lies outside a changed span. Use this as a descriptive diagnostic.

## Paired intervention test

For each same literal codepoint present in both forms, use the
pages where each form has at least one run of that codepoint.
Require 300 such runs in each reading across at least 20 paired
pages. Codepoints are declared by this rule and never by an outcome.
Retain counts for all supported, unsupported and unpaired pages.
For both readings compute E1621's equal-page S2, S3 and D=S2²−S3.
The primary effect is abbreviated D minus expanded D, measured on
the exact same physical page-event set for that sign.

Resample the complete page-event roster 2,000 times at seed
1629000, keeping the paired reading vectors and using each sign's
supported pages in each draw. Save every index and maximum
centered absolute shift across supported signs. The common
descriptive band uses the 95th nearest rank of those maxima.
Also preserve pointwise 2.5th and 97.5th nearest-rank endpoints.
An introduced run obstruction requires abbreviated D above .03,
expanded D at most .03, exact difference above .03 and the
common band's lower endpoint above 1e-10. Reverse the rule for
an obstruction removed in the abbreviated reading. Keep both
directions and every failed criterion. The interval is a
fixed-data group sensitivity, not evidence from independent
editions or a known population sampling scheme.

A positive result shows that this explicitly marked writing
intervention can shift the observed run constraint. A negative
result leaves its presence unestablished here. The two editions
are related readings of the same words and do not map any
historical letter to a Voynich sign. No language ranking, unit
certification, historical copy inference or semantic claim.

Verify marked-span reconstruction, literal Unicode runs, a
known-answer paired effect, support refusal, complete gzip
JSON Lines path and complete candidate retention. Expected under
a minute per phase. Hard caps 180 s, 512 MiB, 16 MiB final and
4 MiB progress. Preserve original failures and close unused
passes. No retry, new symbols, threshold rescue or source expansion.
