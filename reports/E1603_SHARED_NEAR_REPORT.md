# E1603 — One-edit relationships are sensitive to changed transcriptions

## Plain-language account

We asked whether words that differ by one edit in one Voynich
transcription still differ by one edit in the other. We matched word
positions only when every shortest alignment of the joined signs
supported the same match. That let us separate doubtful positions
from actual differences in how securely matched words are recorded.

Where at least one aligned spelling differed, only five of 60 pairs
that were near in either reading were near in both. Twelve were
one edit apart in one reading and exact repeats in the other. The
remaining 43 were near in just one reading and neither near nor exact
in the other. By contrast, all 591 near pairs with identical aligned
spellings were near in both readings. The result passed the frozen
criterion for representation sensitivity.

This tells us which observed relationships are fragile across these
two recordings. It leaves open which recording best describes the
ink and whether the changed words are related in the original text.
It also leaves a much larger set of agreed near relationships available
for future study. A next comparison can test whether the changes
follow productive transcription patterns across words and manuscript
groups, instead of treating all discrepancies alike.

## Frozen evidence

`REPRESENTATION_SENSITIVE_CHANGED_SPELLING_RELATIVES`, `AUDIT_PASS`,
freeze `d031d6f4341b92d940732c39fe285920719a280c`. There were 679
common strict TRAIN lines. Both word positions had to be supported on
every global minimum literal edit path, with a diagonal entering and
leaving each corresponding span. This lets changes occur inside a
span. Near pairs must be one edit apart in both literal and grouped
units within a witness. A grouped collapse counts as other.

| Pair relation on changed literal spellings | Count |
|---|---:|
| Both near | 5 |
| ZL near, IT exact | 5 |
| ZL exact, IT near | 7 |
| ZL near, IT other | 17 |
| ZL other, IT near | 26 |

The changed-literal union of 60 pairs spans 18 physical groups. The
equal-group overlap is 73/540, or 13.519%, with central fixed-data
group range [2.778%, 27.593%]. Its upper endpoint is below the frozen
35% sensitivity limit. The pooled overlap is 5/60, or 8.333%.
The unchanged-spelling diagnostic gives 591/591 across 39 groups.
Among all original near pairs on common lines, 618/633 ZL and
629/664 IT have both word positions universally mapped. Unmapped
pairs are separate from relation changes. The conservative mapping
can reject genuine word matches, and the changed-spelling result
has a particular word and edit composition. The related transcriptions
are neither independent witnesses of meaning nor pristine confirmation.
This is a reproducible conditional constraint, with no certified
intermediate breakthrough.

The independent interior path counts and edit classifications agree
exactly. The largest resampling difference is 5.551e-17. Both native
passes consumed and closed. Producer 5.649 s, auditor 6.152 s and
peak working set below 96 MB. No raw, protected, image or external
source access.
