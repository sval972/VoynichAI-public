_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1606 — Shared or template-specific pairing of separated internal signs

Compare independent preferences at two positions with two alternative
pairing laws. A shared production constraint predicts successful transfer
from other word templates. A memorized family constraint can improve on
the shared rule for seen templates but may lose on unfamiliar word forms.
The test uses complete binary choices and the same available signs,
locations and surrounding spelling for every law.

Read the exact E008 derived TRAIN conversion once per phase. The digest
history is UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008, E1588 and E1599–1605
authored scope and exposure records. Keep the full strict 682/1,575 line
populations separately and record original identity, physical group and
role. Exclude the first actual manuscript word from each tail. No older
transcription-sign study in the two separate readings. It makes no
assumption that a literal sign is a historical writing unit.

## Complete binary alternatives

For each lowercase ASCII word of length at least five, select its
second and penultimate literal signs. These sites are never adjacent.
Keep words with identical masked signs in training and count them as
unscored coverage. For distinct signs compare the original orientation
with their exchange. Both alternatives supply the same fixed skeleton,
unordered signs, length and FIRST/BODY/LAST role of the retained word.
No dictionary, legal-word oracle or query membership filter. A query is
NOVEL when neither complete alternative occurs as a fitting word.
All fitting rows and vocabulary are outside the query physical fold.

INDEPENDENT uses the product of two learned one-site sign probabilities,
then normalizes over the two orientations. Learn each from the full
masked template and role, with eight prior events from the matching
length/role and adjacent-sign context, excluding that exact template.
Smooth the context table by one half per alphabet letter.

SHARED gives the same orientation weights an association factor
`P(a,b)/(P_left(a) P_right(b))`. Learn the joint table from other templates
outside the fold. Use a coarse exact length and tail-role table with a
half count per pair. Interpolate the table at the same first and last
literal signs with eight coarse pseudo-events. Exclude the exact template
from both tables. TEMPLATE estimates an analogous association on the
exact template and role outside the fold, smoothing with eight SHARED
pseudo-events. All three normalize exactly across the same two orders
with identical initial one-site factors. SHARED and TEMPLATE can coincide
where the exact template has no fitting examples. A joint gain concerns
these conditional odds, not a reconstruction of all word probabilities.

## Decisions and verification

Require at least 150 choices in 15 groups and 50 NOVEL choices in 12
groups in each reading. If the support gate fails, save all line identities
and coverage, with no scientific scores. Otherwise use correct-orientation
log2 probability, equal-group differences, and 2,000 fixed group draws.
Seeds are 1606000 plus ten times witness index plus zero for ALL or one
for NOVEL. A winner beats both alternatives in both witnesses on ALL
and NOVEL by more than .01 and .02 bits, respectively, with lower range
endpoint above 1e-10. Otherwise unresolved. No selected sign, weaker
novelty gate or protected rescue. These are related recordings and
adaptively used TRAIN. No language, meaning, generative adequacy or
breakthrough follows directly from the comparison.

Verify identical masks and context for both orientations, exact two-way
normalization, exclusion of the exact template from shared association,
both alternatives unseen, actual compressed JSON Lines intake and
complete audit. Expected below a minute per phase, caps 180 s, 512 MiB,
16 MiB result and 4 MiB progress. Two exact new passes. Preserve first
partials, retire unused passes and never rerun.
