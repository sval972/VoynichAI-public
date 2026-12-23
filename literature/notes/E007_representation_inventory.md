# E007: candidate transcription units

Created 2026-09-19. Qualitative inventory only; no new corpus or conversion outcomes.

## Plain-language explanation

The computer predicts the symbols typed by a modern transcriber. One typed letter need not correspond to one complete manuscript sign. Before interpreting a prediction gain as a property of the original writing, we need to check whether it survives a defensible change in those units. None of the alternatives below supplies a translation or an authoritative inventory of original characters.

| Candidate | Source-grounded distinction | Requirement before an experiment |
| --- | --- | --- |
| Current EVA codepoints | EVA is an analytical transliteration. | Retain the current results as the reference; do not call codepoint count glyph count. |
| Native Currier | Combines some sequences represented by several EVA letters. | Preserve source identity and align loci; a different transcription is not just a different encoding. |
| Native v101 | Uses a different inventory closer to complete signs for some forms. | Document the mapping, exceptions and ambiguities; do not assume one-to-one correspondence with EVA. |
| STA1 detailed units | Two ASCII bytes encode a unit using family and member information. | Parse pairs atomically and preserve boundaries, uncertainty and the exact original spelling. Do not count the two bytes as two signs. |

The first three distinctions follow the maintainer's [transcription overview](https://www.voynich.nu/transcr.html). STA1's representation is described in the [maintainer's STA documentation](https://www.voynich.nu/extra/sta.html). Its family-only projection drops member distinctions: it is a lossy coarsening, not a reversible substitution. Neither detailed units nor families are automatically historical letters.

## Decision and implementation requirements

Prioritize an auditable representation layer before additional model flexibility. Select a small, documented mapping prospectively; do not optimize a segmentation dictionary against model scores. Obtain and pin actual mapping/version/license documentation before implementing it. Preserve source spans and every unconverted or ambiguous case. Detailed mappings require encode/decode round-trip tests; deliberately lossy mappings require an explicit many-to-one ledger instead.

Use the same eligible training loci and supplied boundaries when comparing representations. Report character/atomic-unit budgets separately. Bits per differently defined unit are not directly comparable. For a future predictive comparison, either score probabilities of the same observable strings under a documented mapping, or keep representation-specific diagnostics separate; any many-to-one probability requires aggregation over all preimages, not choosing the easiest spelling. Model context spans and capacity also change with units and need controls.

An independent image review remains necessary to assess whether a proposed unit corresponds to a visible mark. Current six image observations are unresolved and unblinded; they are not gold labels. A contemporary primary-literature novelty audit, including the preprint already listed in the roadmap, must precede a paper claim. E007 establishes the requirements, not the adequacy or novelty of a conversion.
