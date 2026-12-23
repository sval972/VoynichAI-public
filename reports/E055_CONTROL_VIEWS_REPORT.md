# E055 - Frozen control views and book roles

## Plain-language explanation

The comparison texts are now ready for a controlled language test. We made every spelling rule explicit before counting the results: for example, one Hebrew version keeps final letters separate and another treats them as their ordinary forms. Arabic keeps different letters distinct while removing vowel marks. Latin and English also have artificial versions with vowels removed, so missing vowels cannot automatically make a text look specifically Hebrew.

Every change can be traced to the original text. Words that disappear when their vowels are removed are recorded, not quietly forgotten. Nine words from the one Hebrew verse containing the two source-tagged Aramaic words are excluded together under the predeclared rule; their original and transformed spellings remain saved.

All required sample sizes passed. This does not tell us which language Voynich contains. It gives us a fairer way to test the method first on texts whose languages we already know. Next we will check both correct identification and the danger of getting a confident-looking answer when the right language is missing from the candidate list.

## Frozen transformations and provenance

[Protocol](../experiments/E055_control_views_protocol_v1.md), [registration](../data/metadata/E055_preregistration.json), results, [validation](../results/E055/v1/validation.json).

Eight named views cover four languages. Hebrew retains editor-word boundaries, ketiv readings and source flags; slash/pointing removal and five-final-letter folding are explicit. Arabic removes named combining marks and tatweel, preserving wasla and hamza variants. Latin ligatures have literal and expanded views; Latin/English internal apostrophes are removed and hyphens separate words. Artificial vowel deletion removes only a/e/i/o/u, retaining y and any accented letters. No Unicode normalization, source replacement or i/j/u/v merge occurred.

| Source | Input word records | Ineligible records | Empty vowel-deleted outputs |
|---|---:|---:|---:|
| Hebrew | 79,982 | 9 | 0 |
| Arabic | 82,783 | 0 | 0 |
| Latin | 97,432 | 0 | 957 |
| English | 148,974 | 0 | 3,116 |

Final-form folding changes20,106 Hebrew word outputs; ligature expansion changes3,665 Latin outputs. These are transformation diagnostics, not similarity or language features. All23,403 verses remain represented. The one mixed-language verse is excluded in full rather than selectively treating its two annotated words as Hebrew. No unknown morphology flag or unsupported-character failure occurred.

## Roles, support and exposure

GEN/EXO are fitting books; LEV is calibration; NUM/DEU are evaluation. Every view has10,000 fitting tokens,2,000 calibration tokens in four500-token blocks, and4,000 evaluation tokens in eight500-token blocks. All40 book/view support gates pass. These selected128,000 view-token entries are not128,000 independent observations: views share sources, and languages contain related translations. Source inspection had already touched all books structurally; transformed language features/ranking outcomes remain unseen. Earlier detailed source examples came from GEN/EXO.

Each book/view uses its own eligible nonempty sequence. Removing all-vowel words therefore changes selected boundaries in artificial abjads; no parallel-word alignment is claimed. Unselected material and every zero-output record remain preserved. All role selections are disjoint within a view, and no project Voynich validation/test text was accessed.

## Verification and limitations

Fourteen scientific tests and independent regex-based segmentation/normalization reconstruct409,171 input tokens,832,991 view outputs,335,967 delimiter spans,4,073 zero outputs and all128,000 selected entries. Entire extracted non-Hebrew verses reconstruct from word/delimiter spans; Hebrew words retain their editor membership. All1,779 prior hashes remain intact. Run time28.54seconds; output about8.58MB before sealing. No GPU/Azure or active job.

A registration-writing helper initially received a string rather than its required Path type; the error and correction are logged. The protocol text was unchanged and registration completed before any transformed run. The sandbox patch helper could not write the new code; the authorized shell file writer succeeded. No scientific run failed or was discarded.

Preparation readiness passes; language-benchmark validity is still untested. Modern editorial choices and related books limit generalization, and E038 historical glyph controls remain unresolved. [Next design](../experiments/E056_design_brief.md) specifies a small, known-answer multiplicity benchmark with explicit absent-language rejection and anagram invariance checks. No native language rank yet.
