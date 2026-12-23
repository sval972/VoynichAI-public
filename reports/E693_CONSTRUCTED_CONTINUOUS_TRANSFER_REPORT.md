# E693 — Recovering constructed continuous text with explicit key assistance

## Plain-language explanation

**Question.** Can our program recover a hidden letter key when the visible gaps
do not tell us where the original words end? This matters because we have not
established that Voynich gaps correspond to ordinary word boundaries.

**Approach.** We took two fixed 24-word passages from an existing medical text,
removed their word breaks, and encoded them ourselves. We tested ordinary
letter replacement, inserted meaningless symbols, and a symbol that repeats
the preceding letter. The program received varying amounts of the letter key,
plus either an earlier-text dictionary or a dictionary containing every word
in the source work. That second dictionary is deliberate, unusually strong help.
The answers were kept separate from the search inputs.

**Findings.** All 48 tests ran. Eight uniquely recovered the true observed key;
seven more found the true key among alternatives. Seventeen searches reached
their fixed work limit and remain unresolved. Sixteen completed with no answer.
The smaller dictionary could not express either true passage, even with flexible
word breaks. With the full dictionary, even the correct letters permitted
123,648 word divisions for one passage and 11,520 for the other.

**Limits.** This is a control we constructed, with substantial supplied key
knowledge. It is not an authentic cipher broken independently, a language
identification, or a Voynich reading. Recovering letters does not establish the
word divisions or meaning. Failure under an incomplete dictionary does not
show that a language is wrong. A capped search gives no exclusion or uniqueness.

**Next step.** Close this fixed search grid. A separate prospective control should
test whether a frozen character model can recover partially withheld letter
mappings without demanding that every word occur in a dictionary. Keep that
question separate from these completed results and from native decipherment.

## Registered scope and isolation

[Protocol](../experiments/E693_KNOWN_SOURCE_CONTINUOUS_TRANSFER_PROTOCOL.md),
[adapter amendment](../experiments/E693_EXACT_COUNT_ADAPTER_AMENDMENT.md),
[registration](../data/metadata/E693_preregistration.json).
The E694 exact-count adapter preserves E692 search semantics and output fields.
The original solver remains unchanged.

DESIGN uses exactly accepted WORD indices 0–19,999 of unchanged E653/LR077:
20,000 occurrences, 6,104 literal types, 36 characters. Its dictionary, frequency
ordering and six seed-693 opaque codebooks were frozen before parsing selected
later-window values. Fixed windows start at indices 20,000 and 30,000 and contain
24 words each. Their letter streams contain 107 and 105 characters. This whole
source was already exposed DEVELOPMENT material, not a new blind holdout.
FULL_ORACLE is the unchanged 36,948-type vocabulary from the same work.

Each window has three encoders and four withholding conditions K=0/4/8/ALL,
paired across the two lexica. All remaining letter mappings are supplied as
singleton domains. Unknown observed symbols can use every withheld DESIGN
letter, including unobserved ones, and the encoder family's NULL/COPY actions.
Literal values must be distinct. No target, source word cuts or teacher key
enters inference; the builder necessarily uses truth to construct the controls.
Gap annotations occur every three encoded units and affect only a separate
aligned comparator. Lexical cuts do not reset COPY memory or insert letters.

NULL variants insert 26 nulls per passage. NULL_COPY uses four COPY occurrences
in the first and two in the second passage. Source bytes, original cuts,
encoding actions, domains and known/unknown observed-key scopes are preserved.

## Results

| Result | Queries |
|---|---:|
| Completed search | 31 |
| Fixed 100,000-node censor | 17 |
| Phase-unprocessed | 0 |
| True letter stream feasible under supplied dictionary | 24 |
| True observed key found | 15 |
| Unique true observed key and letter stream | 8 |
| Completed with no compatible key | 16 |

All 24 feasible teacher cases use FULL_ORACLE. All 24 DESIGN cases have an
infeasible teacher stream; 16 complete empty and eight remain node-censored.
The first passage has 21/24 original word occurrences in DESIGN; absent forms
are `واحتمل`, `الاختناق`, `الفطر`. The second has 23/24; `والمرار` is absent.
The independent W+ count also establishes that alternative word divisions
cannot express either complete true stream under DESIGN. OOV words alone would
not have established this.

FULL_ORACLE results below give compatible observed-map counts. `U` denotes a
unique true map, `T` means the true map is among alternatives, and `C` means
node-censored with zero maps found. Every completed FULL case includes truth.

| Encoder | K | First passage | Second passage |
|---|---:|---:|---:|
| Literal only | 0 | 1 U | 1 U |
| Literal only | 4 | 1 U | 1 U |
| Literal only | 8 | 1 U | 1 U |
| Literal only | ALL | C | C |
| Literal + NULL | 0 | 1 U | 1 U |
| Literal + NULL | 4 | 2 T | 2 T |
| Literal + NULL | 8 | C | 5 T |
| Literal + NULL | ALL | C | C |
| Literal + NULL + COPY | 0 | 2 T | 2 T |
| Literal + NULL + COPY | 4 | 4 T | 4 T |
| Literal + NULL + COPY | 8 | C | C |
| Literal + NULL + COPY | ALL | C | C |

K=0 literal-only successes are supplied-key round trips, not recovered missing
letter mappings. K=0 NULL cases identify the remaining special role. K=4/8
literal-only cases provide limited positive recovery evidence under strong
oracle anchors and full same-work vocabulary. ALL cases do not demonstrate
recovery. These dependent conditions are not independent accuracy samples.

There are 29 found maps in total: 15 teacher maps and 14 wrong maps producing
14 wrong letter streams (counted across dependent queries). Every found map
fails the imposed every-three-units aligned-word comparator: zero aligned maps.
This demonstrates a gap-assumption failure in this constructed setting, not
that Voynich gaps are misleading.

Correct teacher streams permit exactly 123,648 and 11,520 W+ segmentations
under FULL_ORACLE. Original cuts are legal in all 24 FULL cases, but inference
does not identify them. The first two stored segmentation witnesses are examples,
not the complete set or evidence that the intended cuts are absent.

## Verification and execution

Twenty encoder/domain fixtures pass. Before transfer, the independent prefix
oracle agrees with all 1,024 E692 questions, their 1,024 alternate gap annotations
and 11 fixed examples, including capped frontiers. This oracle tracks viable
word-start positions rather than producer trie states.

The actual audit independently reconstructs DESIGN counts and selected WORDs
from the older lossless E651 span index, checks raw bytes, seeded codebooks,
all encoding steps, withheld domains, teacher round trips and original cuts.
It replays all 48 actual searches under the exact saved budget and agrees on
every map, emitted string, action certificate, segmentation count, prune/node
counter and unfinished frontier. Evaluation classifications agree.

Predictions were frozen before evaluation loaded truth. The search phase took
about 54 seconds; the guarded independent audit about 70 seconds. No phase or
storage cut occurred. All guards were physically clean; no GPU, Azure, new
source, native/protected text, image view, external contact or reset was used.

Machine-readable details:
query outcomes,
summary,
audit,
phase receipt.
The frozen per-query predictions retain every found map and censored frontier.

## Interpretation

Observation: the qualified solver can recover some partially hidden constructed
keys without word-aligned gaps, under unusually helpful alphabet, key and lexical
knowledge. Observation: full letter recovery can coexist with many word divisions.
Inference: dictionary coverage and common-key identifiability need separate tests.
Hypothesis: a prospective dictionary-free character model may reduce the coverage
bottleneck; this report does not test it. No language, physical glyph value,
historical operator or native meaning is established. This fixed transfer grid
is closed; no cap increase or adaptive window/dictionary/anchor rescue follows.
