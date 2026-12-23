_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can a previously seen abbreviation predict an exact editorial expansion?

There are 336 changed word positions across 19 held Fontenay dossiers and 192 across six held French text groups where the historical spelling and both artificial abbreviations can each make a training-supported prediction. This supports a prospective test of exact expansion from a supplied training parallel. It also exposes a limit of that test. A stable arbitrary recoding can preserve every prediction a lookup table makes.

Fontenay supplies 104 original charters in 40 dossiers. The second archive supplies 14 text identifiers in 12 selected groups of BnF fr. 24432, from 81 available groups. Its six held groups are works within one manuscript. An earlier direction test and the Phase 1 ending predictor already used these releases. The grade would be the edition's expansion. These materials supply no newly discovered scribal answer key. [Earlier comparison and source scope](PHASE1_FITTED_MECHANISMS_AND_ABBREVIATION.md)

## How the records were joined

Custody verified all six original offer hashes and the key commitment. A word position is identified by historical group, run ordinal within that group and offset within the run. The two sides of every offer have the same run and token counts. The unchanged twin agrees internally at every position. Across offers the expanded spellings agree under a forward and inverse symbol bijection at every aligned character, covering 59 handles at Fontenay and 58 in the French collection. The fit/held split uses whole groups. Fontenay contributes 9,420/9,408 words in 20/20 dossiers. The French collection contributes 10,103/9,897 words in 6/6 groups. [Admission rules](../experiments/HISTORICAL_OPAQUE_EXPANSION_ADMISSION.md) · [Join and counts](../tools/phase1_expansion_admission.py)

## What a reader could attempt

The columns count **held occurrences**. A recurring input was present in fitting. A seen expansion occurred somewhere in fitting. A single training target means every fit occurrence of this particular input had the same output. Eligibility requires all three and, for the stable sham, an actually recoded sign.

| Collection and input | Changed slots | Recurring input | Seen expansion | Single training target | Eligible |
|---|---:|---:|---:|---:|---:|
| Fontenay diplomatic | 3,910 | 2,660 | 3,087 | 2,398 | 2,392 |
| Fontenay occurrence sham | 3,910 | 842 | 3,087 | 387 | 385 |
| Fontenay stable sham | 3,910 | 2,660 | 3,087 | 2,398 | 2,392 |
| French diplomatic | 1,838 | 1,131 | 1,256 | 974 | 961 |
| French occurrence sham | 1,838 | 577 | 1,256 | 217 | 216 |
| French stable sham | 1,838 | 1,131 | 1,256 | 974 | 961 |

The historical and occurrence-sham inputs changed at exactly the same positions in both collections. At Fontenay 550 distinct changed diplomatic surfaces recur, 531 have a single training target, and 599 distinct held expansions appeared in training. For its occurrence sham these counts are 306, 256 and 599. The corresponding French counts are 175, 173 and 229 for diplomatic forms and 226, 131 and 229 for the occurrence sham. The stable sham has the same type counts as its diplomatic source. The common Fontenay denominator ranges from zero to 58 per held dossier, and the common French denominator from 10 to 50 per held group. Every group, arm and denominator

The stable sham rotates 28 Fontenay and 25 French training-only diplomatic sign types absent from the expanded alphabet in fitting. None occurs in the held expanded inventory. The rotation alters 3,902 of 3,910 changed Fontenay inputs and 1,833 of 1,838 changed French inputs. It preserves length and every letter-equality comparison between a source word and its expansion, including comparisons under an indel alignment. It also preserves equality or inequality of any two diplomatic spellings. Thus a whole-word training lookup will make the **same call or abstention** in both arms at the corresponding position, even when that call is wrong. A genuine advantage over occurrence-by-occurrence noise could reflect a consistent writing convention of either origin.

Rotating training expansions among types of the same length and base-two frequency bin moves 3,099 targets in 69 bins at Fontenay and 3,007 in 54 French bins. The wrong key can change all three arms' predictions on 298 of the 336 common Fontenay slots, distributed across 19 dossiers, and all 192 French slots across six groups. An altered prediction does not establish which prediction is right. No correctness flags were computed.


1. Retain these two existing splits, independently within each archive, and all held groups including the zero-common dossier. Freeze the six input hashes, admission code, output counts and archived bridges. Give the reader only paired fit examples in its own offer alphabet, followed by the held input words. Custody retains positions, expanded controls, historical identities and the grade. Freeze one call per input type before joining the grades.
2. Return the exact ordered expansion only if a training surface always mapped to one expansion. Otherwise abstain. Compare with the most frequent expanded target for a diplomatic input of that length on training pairs, abstaining on ties, and the frozen length/frequency-stratified wrong key applied to the same lookup. Include every held changed site in the overall correct, wrong and abstaining totals. Report unseen answers, nonrecurring inputs and competing training expansions. Show raw outcomes for all three arms on the 336 and 192 common sites. Report the movable wrong-key subset separately.
3. Give each supported held group equal weight for the primary comparison, with exact per-group denominators, and show pooled occurrence and distinct-input results alongside. Identify repeated types crossing groups. As a prospective decision, require a positive group-mean advantage in correct exact calls over **both** comparators in **both** archives and persistence on removing each contributing group. Preserve every wrong call and coverage difference. If either collection fails, retire this lookup for cross-group prioritization on these archives. This is a decision on two finite collections.
4. Compare genuine and occurrence-sham results at common positions. Require exact correspondence of the stable-sham and diplomatic lookup calls under the known bijection as an implementation check. Even successful transfer would measure the ability to reuse a previously attested written expansion given known training pairs. Distinguishing historical abbreviation from a consistent arbitrary code would require evidence outside this lookup. An unfamiliar manuscript supplies neither a paired expansion dictionary nor a verified output spelling here.

This candidate is ready for supervisory adjudication. No study was registered or held answer graded.
