# E1289 — Can earlier lines predict variants in a later line?

4 November 2026. Cycle 43 block 4 decision and prospective protocol.

Select a predictive comparison of earlier-line variant cues.
E1287/E1288 give the references the target line's inventory.
They locate an aggregate spelling-law gap but do not predict
new words. A short-lived cross-line preference predicts gain
from the immediately prior line over the line two back. A
broader page vocabulary can benefit both, with similar gains,
and BASE predicts no advantage. E1159 uses a mixed edit/copy
page cache for complete lines. E1207–E1210 concern exact reuse.
E1189/E1190 concern count or profile persistence. Keep all
these scopes closed. Park further supplied-inventory refinements.

Use exact E1165 derived EVA TRAIN frames and phase-specific
E1193/E1198 fits. Reconcile bounded history misses through E1182,
E1198 and E1286. Four frame and eight numeric passes. Verify
admissions, archived line identity, event count and event hash.
No new fit, raw, protected, image, or external input.

Require three admitted lines with the same exact face, group,
fold, and locus prefix, with both numeric locus suffix and
source index consecutive. Duplicate numeric loci within a
prefix/face are ineligible. No links across omissions.
On the third line score each tail word of grouped length at
least three when both donor lines have at least one word of
that length. The first word on each donor line is eligible as
a donor. Supply target length and actual prior terminal glyph
for every model. No word from the target line is a donor.

BASE is the E1286 stopped spelling law given length and
terminal glyph. For each candidate spelling x, a donor line D
contributes h_D(x), the fraction of its same-length occurrences
at Hamming distance one or two from x. NEAR and FAR each multiply
BASE by 1+h_D(x) and divide by 1+E_BASE[h_D]. Thus they have the
same maximum tilt and a proper distribution over all spellings.
Exact repeats contribute zero to their own donor's indicator.
Retain score differences over BASE without needing absolute
word log probability. There is no adjustment to model strength.

Require 100 matched targets in 12 groups and 60 with different
empirical donor distributions across ten groups in each view
before scoring. Otherwise retain support and stop unassessable.
Report all three pairwise equal-group bits-per-target contrasts
with 2,000 paired group draws and seeds 1289000/1289001.
A unique winner beats both rivals by over .01 bits with lower
bounds above zero in both views. Otherwise unresolved.

Producer computes the expected tilt by weighted donor types
with forward mismatch probabilities. Auditor uses labeled
occurrences and backward mismatch probabilities. Check exact
normalization and relative scores against an owned exhaustive
oracle, and verify link exclusions, gates and archive shapes.
Expected under 60 seconds, caps 300 seconds and 32 MiB per phase.
Preserve partials and retire unused passes. This conditional
test measures predictive utility of earlier lines, not the
historical order of writing, a language, or a reading.
