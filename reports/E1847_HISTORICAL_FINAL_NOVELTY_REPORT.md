# E1847 — Matched unfamiliarity at line ends is stronger in Voynich

## In plain language

We asked whether unfamiliar line-end words are also
common in a known historical edition. We gave every
reading the same fitting budget of 3,000 words. Then we
compared each final word with words of the same two
recorded widths from that line. We excluded historical
lines with known gaps or multiple runs.

The chance of unfamiliarity rose at Voynich line ends
by about 27 percentage points in ZL and 16 in IT. The
historical edition's abbreviated and expanded forms
showed no clear increase. Both Voynich readings had a
larger effect than both historical forms. This
distinguishes these matched samples. It does not show
that the pattern is unique to Voynich or that it comes
from a particular writing system. Next test whether
the difference persists after removing the last two
signs of every word.

## Frozen evidence

**NATIVE_STRONGER_FINAL_NOVELTY**. All four support
gates pass at the common 3,000-token budget.

| Reading | Scored lines / groups | Final | Same-width body | Gap [group range] |
| --- | ---: | ---: | ---: | ---: |
| ZL | 217 / 37 | .4723 | .1991 | +.2732 [+.1481,+.3933] |
| IT | 558 / 42 | .4173 | .2526 | +.1647 [+.0982,+.2268] |
| Wormianus abbreviated | 259 / 94 | .4823 | .4646 | +.0176 [−.0374,+.0743] |
| Wormianus expanded | 259 / 94 | .4136 | .4536 | −.0400 [−.1017,+.0222] |

All four native-over-historical gaps pass the .02
decision through every independent deletion combination.
The gaps range from +.1471 to +.3132 and all lower
resample endpoints are above zero. Body and final rates
average each physical group or page event equally.

The historical scope is 391 intact admitted lines.
It excludes 2,191 lines with recorded barriers and
1,298 with multiple accepted runs. Results compare one
historical edition in two correlated forms, at its
preserved editorial scope. Native readings share
manuscript evidence. Neither matching widths nor
equalizing training exposure matches language, genre,
format or editorial practice. This is a robust
conditional contrast at the tested scope, with no
independent native confirmation or decipherment claim.

## Audit and closure

AUDIT_PASS, maximum delta 1.12e-16. Six exact passes
closed across the E008 TRAIN archive and both E013
historical archives. No raw, protected, images or
outside sources. Native producer 3.46 seconds and
auditor 5.22, under 278 MB. Freeze
f18d10ca4cbec9cc61f3c182455550a93a8e1efd.
[Protocol](../experiments/E1847_HISTORICAL_FINAL_NOVELTY_PROTOCOL.md)
and closure.
