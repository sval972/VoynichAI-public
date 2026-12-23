# E664: dictionary constraints extend true partial maps, but coverage is decisive

## Plain-language explanation

**Question.** After a few known word clues establish some sign values, can
unlabeled words establish more? What happens if the dictionary misses real words?

**Approach.** Start from the earlier4or16correct-clue common maps. Give the
method10000artificial sign-word occurrences with no paired meanings. A word
with one unknown sign supplies possible values from the dictionary; intersect
ALLits relevant contexts and add a value only when they force it. Preserve
words with multiple unknown signs as unresolved. Test later10000word occurrences.

**Findings.** With the full dictionary, the simpler C1/C2systems recover every
one of their36/44sign values. The complex C4system grows from4to53or29to54of
60sign values, all correct against the generating map.
C1/C2read all10000later words exactly. C4reads9597or9665exactly and abstains
on403or335; no wrong determinate readings. Of1609later word TYPESabsent from
both original design and adaptation text, C4reads1607exactly and abstains on2.

All six smaller-design-dictionary cases reject their seed/resource model,
despite the seeds being correct. The resource misses required words; this is
a finite dictionary/model contradiction, not evidence that the true underlying
script or language is wrong.

**Significance.** This is a strong positive control for extending a small,
correctly established map without supplying meanings for the adaptation words.
The4-clue C4case grows from only4certain sign values to53and reads95.97%of
later word occurrences exactly. At the same time, incomplete-resource controls
demonstrate why hard dictionary exclusion must remain carefully scoped.

**Limitations.** These are artificial systems with a known alphabet, correct
oracle word clues and exact word boundaries. FULLcontains every required
word type from the same exposed work; lexical membership of future words is
available even though their paired meanings are withheld. This is not an
independent hidden test or a real-world recovery rate. No native sign, word
meaning, language or manuscript translation is established.

**Next step.** Address incomplete lexical coverage and realistic wrong/noisy
clues before native transfer. Preserve the strong control result and its
assumptions. Do not return to a failed native decoder or assume more language
model capacity resolves semantic ambiguity; E522/E540already show that pitfall.

## Full-resource later-word results

Each row uses10000unlabeled adaptation occurrences then10000later occurrences.
Seed and extended maps are scored on the same later inputs. These repeated
source/control comparisons are descriptive, not independent manuscript evidence.

|Case|Seed->final sign values|Propagation status|Seed exact tokens|Extended exact tokens|Extended abstain|
|---|---:|---|---:|---:|---:|
|C1_K04_FULL_MEDICAL|12->36|COMPLETE_WITNESS|1430|10000|0|
|C1_K16_FULL_MEDICAL|23->36|COMPLETE_WITNESS|6470|10000|0|
|C2_K04_FULL_MEDICAL|10->44|COMPLETE_WITNESS|313|10000|0|
|C2_K16_FULL_MEDICAL|27->44|COMPLETE_WITNESS|4018|10000|0|
|C4_K04_FULL_MEDICAL|4->53|PROPAGATION_STALLED|5|9597|403|
|C4_K16_FULL_MEDICAL|29->54|PROPAGATION_STALLED|3300|9665|335|

All determinate FULLextended predictions are exact, including the separately
recorded different all-single surface aliases. C1/C2COMPLETE_WITNESSmeans every
adaptation word is assigned and belongs to the resource, with sufficient global
key capacity. Both recover the entire generator inventory in this control.
C4PROPAGATION_STALLEDmeans unresolved word constraints remain; it is not a
proved fit, global inconsistency or exhausted full-key search. Its returned
forced values remain useful, and the known teacher independently shows that a
full model exists. No oracle fill is used for predictions.

Later types absent from adaptation total2286(677present in the design work
portion plus1609absent there too). C1/C2read all2286; C4reads2284and abstains
on2. Occurrence/type weighting and all original/new role intersections remain
separate in the full scores. This is generalization to new word combinations
within an already-exposed DEVELOPMENTwork, not a new external test.

## Why the propagation is sound and limited

A fully known word missing from the resource excludes the seed/resource model.
For one unknown distinct sign(possibly repeated), every legal value making the
word a dictionary member is enumerated. Each unit's supports are intersected
across all such words. Only singleton values are committed, simultaneously
after a complete round. Conflicting singleton ownership or an empty intersection
supplies a directly checked exclusion. Multiunknown words remain recorded.

Initial supports retain every value and original dictionary word ID. Later
filters retain every checked word ID and removed values; independent replay
checks each membership operation and initial completeness. No arbitrary first
dictionary candidate, sign overwrite, source-word uniqueness/UDassumption or
convenient exception is introduced. All old bindings and global unused-unit
capacity remain explicit. Raw completion counts of a partial map do not imply
all unresolved dictionary constraints fit.

All six DESIGN_ONLYcases are MODEL_EXCLUDEDbefore any new binding is committed.
Their independently checked proofs and correct original seeds are retained.
Predictions mark the excluded decoder MAP_UNAVAILABLE, while the seed baseline
remains separately readable. Missing-resource failures do not become language
rejections or incorrect forced assignments.

## Scientific verification and preserved implementation history

13scientific fixtures and44032complete small cases check against1320960full
keys. There are7836witnesses,34494checked exclusions,1702stalls. Some stalls
are globally inconsistent; the method correctly makes no feasibility claim.
An additive before-medical L1/L4audit checks1024more cases/446464full keys plus
a long repeated four-character-code fixture. Every forced binding agrees with
every feasible full key; no false negative occurs. Original qualification
files remain unchanged. Total45056source-free cases/1767424full-key checks.

All12medical traces, dictionary/seed/input memberships, forced bindings,
negative proofs and311736later canonical/alias/map prediction records replay
independently. All FULLforced values agree with the teacher after propagation
freeze. All P1–P4predictions pass in their specified scopes. No actual teacher
values or adaptation word labels enter propagation; future words enter scoring
only after prediction freeze.

An unexecuted preparation dependency-list edit briefly touched an already
frozen freezer. The candidate edit is preserved, the original exact hash is
restored and verified, and a separate additive preparation freezer records the
reader dependency. No qualification/output result was changed or rerun.
Recovery receipt.

Ten physical storage guards finish cleanly. Extension/audit about9/21s,
prediction/audit about11/9s. No caps/censors on medical cases. No native/
protected text/image, GPU/Azure, download, publication/contact, reset, changed
source/tokenization or closed-gate extension.

[Protocol](../experiments/E664_DICTIONARY_FORCED_EXTENSION_PROTOCOL.md),
extension audit,
complete future-word scores.
