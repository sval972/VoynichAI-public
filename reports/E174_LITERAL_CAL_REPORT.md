# E174: The unchanged literal32 reader contract on previously qualified CAL sources

## Frozen question and exposure

Can both already qualified CAL sources provide at least five whole lines under the literal policy defined from FIT, and, conditionally, do the fixed readers transport? All four E172 endpoints, labels, policy, frontend, source identities, geometry and decoders were fixed before this new qualification. [Protocol](../experiments/E174_literal_CAL_protocol_v1.md), [registration](../data/metadata/E174_preregistration.json), exposure.

This is an adaptive follow-up to the preserved [E166 failed qualification](E166_CAL_QUALIFICATION_FAILURE_REPORT.md). CAL text/pixels were exposed then for qualification; they are not pristine confirmation. No CAL label/sign selected the literal alphabet, features, architecture, training settings or a winning model. The prospective recurrent design is separately dated in pre-CAL version2. No training, source substitution, normalization, String merge or contour repair occurred.

## Qualification

| Source | All lines | Original ready | Literal32 eligible | Literal32 ready | Ready reference characters |
|---|---|---|---|---|---|
| cal01 | 29 | 0 | 29 | 26 | 1023 |
| cal02 | 56 | 25 | 52 | 52 | 1241 |

The minimum-five-in-each-source prediction is **PASS**. Every85original line and exact reference remains, including original25eligible lines. Eligibility accepts documentary apostrophe and colon already specified by E170, excludes all<>[]()/markers and other undeclared codepoints, and retains whole-line exclusions/time/geometry caps. Reason counts, qualification summary.

The qualification gate passed and every eligible line entered conditional recognition.

## Conditional reading, beam32

| Arm | CAL01 CER | CAL02 CER | Exact lines |
|---|---|---|---|
| paired_coarse | 74.5846% | 68.8961% | 0 |
| mispaired_coarse | 76.8328% | 85.0121% | 0 |
| paired_fine | 75.5621% | 70.0242% | 0 |
| mispaired_fine | 81.3294% | 84.0451% | 0 |

CER counts character edits divided by references and can exceed100%. Previously qualified source groups and documentary identities do not establish independent scribes, historical allograph fidelity or a representative population. Both paired and wrong-target-trained arms remain; no model winner is chosen.

## Conditional matched-white controls

| Arm | Decoder | Nonempty answers | Insertions |
|---|---|---|---|
| paired_coarse | greedy | 0 | 0 |
| paired_coarse | beam32 | 0 | 0 |
| mispaired_coarse | greedy | 0 | 0 |
| mispaired_coarse | beam32 | 0 | 0 |
| paired_fine | greedy | 0 | 0 |
| paired_fine | beam32 | 0 | 0 |
| mispaired_fine | greedy | 0 | 0 |
| mispaired_fine | beam32 | 0 | 0 |

Whites are construction-level synthetic controls matched to each eligible time length; they are not natural page backgrounds or independent manuscript samples. Empty-reference CER is undefined.

- Training correspondence transported in each source, both architectures: **PASS**.
- Every paired source beamCER<=50%: **FAIL**.
- All paired matched-white answers empty: **PASS**.
- Conditional joint readiness: **FAIL**.

## Verification and limits

131 unchanged fixtures pass. Independently checked85DOMqualifications/85raw spans preserve all25original labels; 156scalar features, 1248outputs,32source/white metrics and32subset metrics are verified. 2496selected/reference graph probabilities and19968beam bounds are checked. The original E172modelhash is unchanged before/after; 11851priorsealedpaths pass. Validation, [summary](../results/E174/v1/summary.json), metrics, subsets. Gates and unmeasured outcomes are distinguished explicitly.

No externalFINAL,unselected,author-test or native content is used. No language/cipher/translation, actualglyph certification or rights upgrade is claimed. No GPU,Azure,publication or contact. Earlier source-policy failures and old models remain immutable.

## Next step

[Deterministic natural-page candidate controls](../experiments/E175_design_brief.md) can challenge synthetic-only refusal within existing FIT images, with provisional visual annotations frozen before scores. [Source-free recurrent mathematics](../experiments/E176_recurrent_design_brief_v2.md) is a separate pre-CAL FIT-derived direction and requires numerical qualification before any fitting. Neither direction may retroactively repair this evaluation.

## Plain-language explanation

We applied the practice-defined label rules to two manuscript pages that we had already opened for an earlier check. We kept the readers fixed and did not change rules to make those pages easier. One page provides 26ready lines and the other 52.

Both pages met the minimum, so we measured all the fixed readers on every eligible line. The tables retain every model and failed check; this is a follow-up on previously inspected material, not an untouched final test.

The correctly paired readers still made about 72 to 73 character edits per 100 reference characters, averaging the two pages equally. They beat readers trained on deliberately wrong pairings, but missed the required reading standard and produced no exactly correct line. This is evidence of some transferable image information, not a usable reader.

The calculation and preservation checks passed, and no model was trained on these pages. Next we will investigate natural page regions and check the mathematics of a reader that can use wider image context. Physical glyph labels and source independence remain uncertain. No Voynich word has been deciphered.
