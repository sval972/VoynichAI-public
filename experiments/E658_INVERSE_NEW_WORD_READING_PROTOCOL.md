# E658: complete new-word candidate readings under saved partial keys

Exploratory DEVELOPMENT follow-up to E657, not a rescue of E648 or a native fit.
Forward predictions can abstain or fail. Now ask whether a new ciphertext has
one correct candidate, several candidates, a confidently wrong candidate, or none.

## Fixed questions

Use ALL67unchanged E650/E652positive partial maps and the exact E644models,
teacher keys and E590lexica. Select32unused-fitting-word strings per query by
ascending SHA256(b'E658-word-v1\0'+UTF8(word)), lexical tie-break; no selection
by E657prediction status, length, frequency or favorable result. The fitting
strings are all42intended strings; deduplicate before exclusion. Keep original
dictionary IDs and all selected strings. If fewer32exist, include all, explicit.
No Arabic saved positives exist, so no medical-source transfer claim.

Generate each artificial ciphertext by its original full teacher key. Candidate
bank is the ENTIREoriginal dictionary including fitting words, without using
the selected target's identity. Keep a candidate word iff some injective
nonempty length1..2codeword map on the original unit/atom inventory extends
the saved partial map and encodes that candidate to the exact ciphertext.
Existing partial maps already witness all42old fitting groups; any extension
preserves those witnessed equations/hints. Each candidate may require a DIFFERENT
extension. Do not imply that all candidates share one completion, that new words
are jointly decoded, or that the cylinder exhausts every possible fitted key.

Return all candidate IDs plus one literal extension witness each. Exhaustive
candidate/partition processing is required for a zero/unique result. Censored
local calls/dictionary scans cannot establish absence or uniqueness. Check
original global codeword capacity and all unchanged partial assignments;
do not impose UD, expand max length, pad arbitrary keys or fix wrong values.

Also compute TWOcomparison sets on the same ciphertext/candidate bank:
VISIBLE_ONLY uses only words whose units are ALREADYassigned in the partial
map; this can hide candidates and must not be called complete.
TEACHER_FULL uses the known teacher map (oracle comparator, not decoder recovery).
Classify the complete saved-cylinder result as NO_CANDIDATE, UNIQUE_CORRECT,
UNIQUE_WRONG, AMBIGUOUS_INCLUDES_TRUTH or AMBIGUOUS_EXCLUDES_TRUTH. Preserve
all IDs/positive witnesses, target inclusion, teacher ambiguity and visible-only
changes. Report arm/view/style/k and original partial-map truth class without
treating overlapping queries/words as independent samples. No p-values/ranking.

P1 every visible candidate must occur in the complete set; all witnesses verify.
P2 every teacher-full set contains the target; prefix-marker UDteacher has
one teacher-full candidate for distinct dictionary word sequences.
P3 informed prediction: at least one VISIBLE_ONLYunique reading changes when
unassigned units are properly allowed (additional candidates or missing true
word); P3may fail. Unique complete readings can still be wrong under a wrong
saved key, so never equate uniqueness with truth. No native transfer gate.

## Qualification and execution

Before control readings, freeze code and scientific fixtures. Qualify every
43injective partial map on2units/6binary length1..2codewords, every binary raw
string length1..6(126), and all2-unit word strings length1..4(30):162540
candidate questions against enumeration of all30full injective keys that
extend each partial. Capacity includes units absent from the word. Meaningful
fixtures cover repeated units, injectivity ownership from an unused bound
unit, missing values, no erasure, capacity failure, wrong unique/visible-only
ambiguity, arbitrary unused assignment preservation and explicit censorship.

The producer uses prefix recursion with existing bindings and bounds. Independent
auditor uses per-unbound-unit codeword LENGTHvectors and literal whole-word
slicing, checking repeat/ownership/extension and candidate completeness without
producer imports. Freeze outputs before audit, replay hash selection/teacher raw,
all dictionary candidates and every summary/witness/capacity certificate.

CPU <=600s per phase, <=256MiB, stop/checkpoint after query at
cache/E658_STOP_AFTER_CURRENT_QUERY. Expected several minutes; notify before a
longer budget. No native text/image, downloads, GPU/Azure, publication/contact,
reset, source mutation or closed-gate bypass. Preserve failures, plain-language
report and local commit.

