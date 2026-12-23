# E084 — Preserved-final-set feasibility depends on representation

Completed2026-09-27. Exact conditional mechanism test on already exposed training data. No language identification or decipherment.

## Plain-language explanation

We tested a narrow version of the ending-letter clue: suppose five different letters can occur only once per word, because each is a special word-ending form. If someone scrambles the letters inside each word, their positions disappear, but the rule “at most one of these five per word” survives. A program can look for every set of five manuscript symbols that follows that rule.

The answer changes with the transcription. One witness has suitable sets; the other does not. The passing witness includes extremely rare signs, which makes accidental compatibility easy. When we allow some ending letters to be missing from the sample, every EVA transcription passes. In several cases the test becomes completely uninformative: there are few enough observed symbols to call every one an ordinary letter and leave all five endings absent.

A second way of grouping the written signs produces more than27 observed units, too many for the assumed one-to-one27-letter model. That is a mismatch with this particular model, not proof that the manuscript is not Hebrew. We have not established the correct letter units or medieval ending-letter practice. The useful result is that a superficial match to five ending letters would be weak evidence. We will preserve these limits and broaden the decoder's known-answer controls beyond the single biblical text family, rather than choose a favorable transcription or invent letter values.

## Frozen mechanism and proof

[Protocol](../experiments/E084_final_set_protocol_v1.md), [registration](../data/metadata/E084_preregistration.json). Assumptions:22 ordinary plus5 distinct final identities; at most one occurrence from the final set per source word; final forms realized before arbitrary word-internal permutation; fixed injective substitution; preserved words and unit counts; no errors, folding, homophony or alternative segmentation. This is not asserted as universal medieval Hebrew practice, and it is not the whole Hauer–Kondrak pipeline.

Any symbol repeated within a word cannot belong to an exact final set. Eligible symbols that co-occur cannot both belong. Let alpha be the largest mutually compatible set and N the observed inventory. The abstract model with missing finals allowed is feasible exactly when N<=27 and alpha>=max(0,N-22). If N<=22, assigning every observed symbol to an ordinary identity always passes this count test. Requiring all five observed additionally needs alpha>=5. Sufficiency here means only that abstract identity slots can be allocated; it does not produce Hebrew words, sounds, grammar or original letter order.

All32 existing E030 views were retained with separate witnesses, spacing policies, cohorts and EVA/STA units. No filtering on frequency, selected folios or result quality. The main47/28/26 physical-group split is unchanged; native validation/test text was not read. These overlapping views are sensitivities, not32 independent replications.

## Primary strict witness-matched results

The common679 loci span43 physical groups. IT has5,702 word occurrences and ZL5,647 because witness tokenization remains separate.

| Witness / units | Observed N | Largest compatible set | Feasible five-sets, ignoring capacity | All five observed, 27 slots | Missing finals allowed, 27 slots |
|---|---:|---:|---:|---|---|
| IT / EVA |20|4|0|Fail|Pass, vacuous|
| ZL / EVA |23|6|26|Pass|Pass|
| IT / STA |37|14|8,855|Fail, inventory|Fail, inventory|
| ZL / STA |37|14|12,034|Fail, inventory|Fail, inventory|

The ZL EVA lexicographically first maximum is `{b,f,g,j,u,x}`. Their observed occurrence counts are respectively1,54,12,3,2,2, across1,21,8,3,2,2 physical groups. These are transcription labels, not sound values. All26 five-sets and all symbol supports remain in the outputs; none is selected as the real final set. No rarity threshold was introduced after seeing this result.

Across all16 EVA sensitivity panels, missing-allowed feasibility passes. All eight IT EVA panels fail observed-five feasibility; all eight ZL EVA panels pass it. ZL has2–29 five-sets depending on spacing/cohort; IT has none. All16 STA panels have37–47 observed units, exceeding27, even though many purely combinatorial five-sets exist. Inventory and co-occurrence failures are therefore reported separately.

Full summary, factorized symbol support and graph witnesses accompany compressed complete five-set lists. A graph witness names the actual source/view/locus/token index and unchanged token units. Large numbers of sets are ambiguity, not additional evidence.

## Computation, failure and independent checks

The first run is preserved. Exhaustively visiting all independent subsets hit the registered2million-state cap on the second, STA configuration. The first EVA result had already been exposed. A [registered computational repair](../experiments/E084_computational_repair_v2.md) kept every scientific endpoint and input unchanged, used an exact component-factored independence polynomial for the maximum, and enumerated only size-five sets. Support is stored once per symbol rather than copied into every set. V1 code, tests and partial outputs remain immutable. V2 is an explicitly informed computational repair, not a new blind experiment.

The completed native run took18.8seconds on localCPU. [Independent verification](../results/E084/v2/validation.json) reconstructed all32 graphs, repetition/edge witnesses, supports, denominators and capacity decisions. It tested1,140,837 eligible five-combinations directly and checked maximum size/count/certificates using a distinct maximal-clique algorithm (1,617 states).18 tests passed, including exhaustive small constructed injections and random graph controls; all3,894 prior unique hashes passed. Intermediate polynomial coefficients are not separately promoted as research findings. No GPU/Azure or active process.

## Warranted conclusion and next step

Observation: strict five-set compatibility differs across witnesses; the missing-allowed EVA condition passes everywhere; canonical inventories exceed the assumed capacity. Inference: this clue is not presently a transcription-robust native discriminator, and the permissive version has weak or vacuous restrictions. Neither Hebrew nor arbitrary anagrams are generally accepted or rejected. Final/base folding, alternate units, noise and historical exceptions would be distinct models needing independent justification, not automatic repairs.

Close this exact-constraint lane without optimizing exceptions or merging signs to improve the result. [E085](../experiments/E085_design_brief.md) prepares broader independently sourced, non-biblical known-answer controls. This addresses a remaining limitation of the decoder studies; it does not open native decoding or replace the unresolved historical glyph evidence.
