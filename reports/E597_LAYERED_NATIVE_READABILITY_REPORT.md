_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E597 — A valid word fit can still have ambiguous decoding

14 October 2026. Inputs registered and frozen before diagnostics; outputs frozen before independent audit. No new native text, image or dictionary.

## Plain-language explanation

**Question.** Can a proposed rule be read reliably, or can different letter sequences produce exactly the same symbols?

**Approach.** We examined the saved rules, retaining only letter values actually needed by their chosen six words. We checked two levels separately: formal transcription symbols used by the solver, and the spellings those symbols produce when written as the original transcription. A second algorithm independently verified the answers and saved explicit examples of ambiguity.

**Finding.** Among 256 selected base rules, 78 are unambiguous at the formal-symbol level, but only four are unambiguous after rendering. All six earlier English/Hebrew/Latin candidate-word rules have a rendered ambiguity. For example, the English candidate M0333 assigns two distinct letter units to the same rendered string `iin`.

**Significance.** A rule can fit the six words and still fail to give a single answer when reading arbitrary symbol sequences. The two layers matter: a computer's distinct formal labels may become ambiguous when expressed as transcription spellings. We also constructed and independently verified 79 complete rules that are unambiguous **at the formal layer**, while preserving their six-word fits.

**Limits.** These are diagnostics of selected saved rules, not every possible rule. A bad selected rule does not eliminate its entire case or language. Real writing may use vocabulary or context to resolve ambiguity; this test asks for unambiguous reading of arbitrary unit strings. The four remaining partial rules are correlated first-search results, not evidence for a preferred language. Formal symbols and transcription spellings still do not establish physical glyph boundaries, sounds or meanings.

**Next step.** Test independently selected additional training words while preserving all source route alternatives. If a candidate survives, assess its broader coverage and ambiguity. An explicit search requiring globally unambiguous decoding would need a separately qualified model; we cannot silently apply this criterion to the old positive-only search.

## Exact diagnostics

The 262 cases comprise all 256 E595 native two-symbol cell certificates and all six E595 candidate-word certificates. For each base certificate, select the first sorted fully bound lexical witness per sorted raw type. Candidate cases retain the exact registered word queries. Project to the union of units in those words, removing incidental solver assignments while preserving all equations.

| Selected certificate sample | Formal UD | Formal non-UD | Rendered UD | Rendered non-UD |
|---|---:|---:|---:|---:|
| Native base cells | 78 | 178 | 4 | 252 |
| Six earlier candidate words | 1 | 5 | 0 | 6 |

All diagnostics complete; no product-oracle censorship. UD means globally uniquely decodable codewords over arbitrary unit sequences, not unique dictionary message recovery. Counts describe the first selected certificate in each correlated source case, not the fraction of its full key family and not posterior language probabilities.

The four rendered-UD partial certificates are M0315/M0355/M0443/M0483: LA_EXPANDED, FORWARD, routes5/10 under both source definitions. They reuse related patterns and first-witness search choices. Do not promote Latin on this basis. Five of the six earlier candidate partial formal codebooks are also non-UD; one is formal UD but rendered non-UD. Explicit rendered collision strings for M0277/M0294/M0301/M0303/M0331/M0333 are `otain`, `aii`, `ly`, `al`, `ot`, `iin`, with distinct unit sequences saved in the independent diagnostics.

## Rendering, extensions and evidence

Forward composition renders each formal codeword directly. REVERSED_UNITS composition reverses the formal atoms within each unit code and reverses plaintext unit order to replay a surface word. It does not reverse characters inside the spelling of an atom. Every original selected surface word round-trips exactly to one of the unchanged E501 six query types; every used native spelling is literal lowercase ASCII. No source directive is executed.

For each formal UD partial codebook, the full original alphabet supplies enough unused atoms for distinct singleton values for remaining plaintext units. A fresh singleton cannot occur inside any existing codeword, so it separates uniquely parsed existing runs. All **79** concrete full extensions pass original unit coverage, injectivity, code bound, positive equations and independent product-automaton UD verification. They prove existence of full formally UD rules for those chosen cases; they do not prove rendered/physical readability, key uniqueness or meaning. No UD completion count is claimed. E592's positive alphabet reduction is not used as a UD equivalence.

Eight scientific tests pass, including all 120 binary length1/2 three-unit partial keys, nuisance projection, literal rendering aliases, atom/character reversal distinction and fresh-atom extension refusal. The independent audit imports none of the production projection, renderer or remainder modules. It reconstructs case membership/word choices from source certificates, checks positive equations and rendering, verifies UD closure certificates, replays 489 non-alias partial-layer product checks and checks all 79 full extensions. Direct rendered aliases carry singleton unit collision certificates. All negative collision sequences literally concatenate to the same nonempty string. P1–P5 pass.


Artifacts: [protocol](../experiments/E597_LAYERED_NATIVE_READABILITY_PROTOCOL.md), [scope proof](../research/notes/E597_LAYERED_READABILITY_PROOF.md), frozen cases, [summary](../results/E597/v1/summary.json), independent collision/extension diagnostics, audit. Local CPU only; no network, Azure, publication, researcher contact or reset.

## Research decision

Keep the exact distinction between existence, unambiguous code parsing, dictionary reading and semantic interpretation. E595 remains a positive feasibility result; E596 remains a finite-vocabulary whole-training coverage bound. Neither is overturned by a bad chosen codebook. Next qualify observation-option search so added training words retain **alternative** formal routes instead of incorrectly requiring every spelling decomposition simultaneously. Candidate checks must allow alternative keys consistent with their selected words, rather than freezing incidental assignments.
