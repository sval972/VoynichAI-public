# E039 — What the published generator does near a line end

2026-09-22. Completed static source audit, not a generator experiment or manuscript decipherment.

## Plain-language explanation

**Question.** We found that some Voynich endings strongly prefer the ends of written lines. Could a copying-and-editing program deliberately produce something similar, without identifying a language?

**Approach.** We read the exact version of the published generator already preserved in this project. We followed a proposed word through its line-space check, ending changes, acceptance and saving. We did not generate new text or change the manuscript data.

**Finding.** Yes, there is a direct built-in mechanism worth testing. When a proposed word would fill or exceed the remaining space, the program changes certain endings: for example, `or` becomes `om`, and `ar` becomes `am`. Those changes do not even make the word shorter. The rule acts as an ending convention as well as part of a shortening procedure. Other rules can change endings again, and some proposed words never get printed.

**Limitations.** Finding a rule does not tell us how often it succeeds, how closely the resulting pattern matches Voynich, or whether the manuscript was made this way. The author designed the program with Voynich in mind, so resemblance would not be an independent discovery of the manuscript's method. We have not established that r and m represent the same letter, or that the language is Hebrew.

**Next step.** Count the endings in the two unchanged texts previously produced by the program. Preserve exceptions and differences between the two runs. Only a later tracing experiment could assign individual finished words to particular rules.

## Sources and scope

Frozen [protocol](../experiments/E039_terminal_mechanism_protocol_v1.md) and [registration](../data/metadata/E039_preregistration.json). Eight original files inspected, within the twelve-file cap. Exact source bytes, Git blob identities and 23 selected line ranges are preserved in results and anchors.

Source: Torsten Timm's [SelfCitationTextgenerator](https://github.com/TorstenTimm/SelfCitationTextgenerator/tree/a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7), pinned commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7. This audit uses cached original files; no new download, optional dictionary inspection, runtime execution, activation census, model fitting or native corpus calculation. Existing E026 build provenance is additional documentation, not an extra original algorithm file. The separate E029 prefix-lineage question stays deferred.

## Observed source behavior

1. **Line budget and paragraph state.** `SelfCitationTextGenerator.java:155–175` uses configured maximum length 55. Paragraph-final lines draw a smaller budget and clamp it to minimum 15; this changes available space, not the terminal mapping. Length is the Java spelling-string length, not a measured manuscript width or canonical glyph count (`GlyphGroup.java:27–28`). Paragraph-final state is chosen earlier, including page boundaries and a probabilistic paragraph decision (generator:119–144).
2. **Proposals and pre-trim filters.** `SlimGroupMorpher.java:48–188,206–216` proposes changed groups, sometimes more than one. The outer generator applies first-group validity, repetition/type filters and a forced-usage escape before the trim step (generator:224–260). Proposal selection is stochastic; it is not the same event as final emission.
3. **Exact trigger.** The condition is `availablePlaceInLine - morphedGroup.length() <= 0` (generator:263). Equality triggers the routine: the comment about insufficient space understates the branch. It operates on every candidate group in the accepted list, before any new separator space is deducted.
4. **Deterministic ending lookup first.** `tryToTrim` copies internal tokens, replaces the last token through `Glyph.replaceLineFinalGlyph`, and updates length (generator:313–327; Glyph:306–313). There is no random draw in this routine. Conditional on reaching it with a particular token list, the table lookup is deterministic; the probability of reaching it is not estimated here.
5. **Further shortening.** If still too long, scan tokens from the beginning for shorter substitutions, then remove leading tokens while more than two remain (generator:329–349). `Glyph.searchShorterGlyph` chooses the first strictly shorter best single-token substitution encountered in table order; it does not sample the table's probability thresholds (Glyph:493–513). The scan includes the final token, so a terminal lookup is not an unconditional guarantee of that spelling's survival.
6. **Acceptance and continuation.** A resulting group is emitted only if it fits the pre-separator available budget (generator:267–291). A required separator is then appended and subtracted, allowing the emitted line to exceed its nominal budget by one character in an exact-fit noninitial case. The loop can continue through later proposed groups or another iteration; its stopping test also includes failed-fit attempts (generator:173). Thus `tryToTrim` is not proof that a proposal is the eventual physical last word. Rejection and later continuation must be retained in any future attribution trace.
7. **Emission.** Accepted spellings are appended directly, retained as source groups for later generation, and returned (generator:282–304). `Config.java:480–483` appends each generated line to the saved text without a final spelling rewrite; `FileTools.java:71–78` writes the resulting bytes.

## Complete line-terminal replacement table

| Input internal token | Output | Change in spelling length |
|---|---|---:|
| ol | om | 0 |
| or | om | 0 |
| al | am | 0 |
| ar | am | 0 |
| om | og | 0 |
| am | ag | 0 |
| im | mg | 0 |
| in | n | -1 |
| iin | im | -1 |
| iiin | im | -2 |

`Glyph.java:218–231` supplies all ten entries. Tokens absent from the table are unchanged by the lookup. This is not a universal final-character `r → m` rule: bare r, ir and iir are absent. The internal tokenization groups sequences such as or, ar and iin (`GlyphGroup.java:52–68`; Glyph:153–197), so project EVA/STA analysis units must not be confused with these program tokens.

Other preserved paths complicate any common-letter interpretation. The regular replacement tables allow om/am to turn into other endings; the word-final substitution table differs from the line-terminal table (Glyph:57–69,110–126). The ingroup map includes m→r and g→r (Glyph:233–243), used in the first copy of a self-combination (AbstractBaseGroupMorpher:350–385). That is a within-word operation, not a generic interior-line reversal. The declaration `lineFinalGlyphs = {"m", "g"}` and its suffix predicate describe a preference; they do not enforce a ban on nonfinal occurrences. No activation rates or exhaustive reachability proof are claimed for these secondary paths.

## Interpretation and predictions

**Observation:** the inspected source directly encodes a line-budget-associated terminal convention, including same-base r/m outcomes for or/ar inputs. **Inference:** a finished-output m preference is plausible without a language decoder; it remains to be measured in the fixed outputs. **Hypothesis:** copying plus layout conventions could explain part of the manuscript's positional structure. **Unresolved:** the manuscript mechanism, sound values, common-letter identity, historical plausibility, and the fraction of generated effects attributable to this rule.

For the next registered descriptive study, predict higher m share among r/m-ending last words than among r/m-ending nonlast words in both fixed outputs. This is a prediction about already-existing but not yet terminal-counted artifacts, not a fresh model-population test. Reject or qualify that prediction if either seed disagrees or has insufficient denominators. Do not tune rules, choose a favorable seed, treat two outputs as independent historical witnesses, or present a hand-coded fit as independent evidence for H004/H009/H011.

## Verification and preservation

[Independent checks](../results/E039/v1/validation.json) pass: eight original Git blobs, 23 exact source anchors, all ten terminal map entries, six relevant Java files byte-identical to E026's restricted primary build, and Config identical outside its previously disclosed initialization adaptation. All 759 prior unique hashes remain intact. This checks provenance and documentary extraction, not a formal proof of the semantic interpretation. No numerical analysis algorithm was introduced; no statistical test suite or runtime fixture execution is claimed.

The first recorder incorrectly assumed upstream basenames were unique; two conf.properties paths exist. Its code and failure are preserved, and the mapping was corrected to E024's pinned source/src/main/resources/conf.properties. The dependent verification initially had no result to read; successful outputs were written only afterward. Earlier shell regex quoting also failed without changing any source. E026's separate statistics-only adaptation remains disclosed; this audit does not claim binary equivalence to an unmodified upstream build.

No main holdout use, corpus correction, GPU, Azure resource or background process. Historical-source readiness failures from E038 remain open. Next: [E040 fixed-output design](../experiments/E040_design_brief.md).
