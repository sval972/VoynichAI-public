# E1697 — Within-reading sign affinities help, with no joint win over aligned differences

## In plain language

We tested unfamiliar words that can be reached from an earlier
word by changing one interior sign. Every model was told that
this kind of edit occurred. They had to predict the exact new
spelling without knowing the donor, site or replacement sign.
One used ordinary sign frequency. Two others learned sign pairs
from different evidence, either words in one transcription or
differences between the two transcriptions at securely aligned
positions.

Pairs learned within each transcription improved forecasts over
ordinary frequency. They beat the aligned-difference model in IT.
The ZL comparison remains uncertain. All three models also expect
too many edited targets with possible i or e paths. This leaves
open how much of the typed pattern comes from differences in
recording. Next test whether repeated words' changes cluster
after matching each individual word's predicted change probability.

## Frozen evidence

UNRESOLVED_ALIGNMENT_EDIT, AUDIT_PASS 2.220e-16.
Freeze 4ebeac791efc6a3eb022226084d98817d5996006.
There are 679 common lines and 4,855 universally mapped slots.
Both words qualify by length and alphabet at 3,321 slots.
62 have an eligible interior substitution across witnesses.
After per-group deduplication the fitting folds retain 33–57
aligned observations in 15–22 groups. The typed edge counts
are 469–693 before matching their effective weight to ALIGN.
The score targets are 42/144 strict novel edited words across
17/28 groups.

| Conditional gain in bits per edit | ZL | IT |
| --- | --- | --- |
| TYPED minus FREQ | +.34245 [.16403,.53439] | +.31732 [.13422,.49215] |
| ALIGN minus FREQ | +.19102 [.00108,.39649] | +.05967 [−.17446,.26317] |
| TYPED minus ALIGN | +.15144 [−.05571,.40378] | +.25765 [.08027,.47666] |

The direct contrast fails the frozen joint criterion.
Conditional generated minim-path rates range from 433.073
to 460.634 per 1,000 in ZL and 443.783 to 486.905 in IT,
against observed 352.941/338.841. None passes both rate checks.
The indicator asks whether any compatible donor path touches
i or e. It does not select a historical donor or assign an actual
pen stroke. Effective count matching and common support isolate
predictive preference, not independence of the transcriptions.

Two exact E008 derived TRAIN passes closed. Both under 10 s
and 188 MB. All 294 conditional cohort hashes agree in audit.
No protected, raw, images, outside source, previous result payload
or native retry. No corrected reading, language or meaning result.
