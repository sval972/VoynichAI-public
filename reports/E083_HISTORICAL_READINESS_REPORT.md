# E083 — Historical terminal-form source readiness

Completed 2026-09-27 (America/Chicago). Documentary audit; no Voynich-language result or terminal-form frequency analysis.

## Plain-language explanation

The question was whether we could find historical Hebrew-script handwriting with trustworthy transcriptions, so that we could test the idea that some Voynich signs behave like special word-ending letters. A modern printed text is not enough: a transcriber might silently replace an unusual handwritten shape with an ordinary letter.

We recovered a useful catalogue and small samples from BiblIA, and clarified the inventory of a second, previously examined dataset. BiblIA lists 202 images across 94 library-and-shelfmark combinations. We downloaded only selected archive pieces, then checked that a sample picture and its transcription coordinates agree. Neither source yet explains unusual ending-letter treatment and uncertainty well enough for our intended comparison. Rights for some image components also remain unresolved.

This is progress in preparing reliable evidence, not a decipherment breakthrough. The next test can still investigate the ending-letter clue, but only as a conditional mathematical question: if five distinct ending letters were preserved while words were scrambled, what necessary restrictions would remain? That test must not pretend we have established how medieval scribes or these transcribers handled the letters.

## Fixed scope and provenance

[Protocol](../experiments/E083_historical_readiness_protocol_v1.md), [registration](../data/metadata/E083_preregistration.json), discovery ledger, HTTP acquisition ledger. Candidate order remained BiblIA then Vienna; no replacement candidate or relaxed gate.

There is a registration timing deviation: the protocol text existed before discovery, but the formal JSON registration was still completing its prior-hash audit when the first BiblIA landing page was opened. Its dataset size, ALTO description and licence label are prior exposure. All later discovery and all raw HTTP acquisition followed completed registration; no criterion or selection rule changed. Operations records this explicitly. This audit is not perfectly blind preregistration.

Six search queries, 37 raw HTTP attempts and 5,338,630 downloaded body bytes were used. Failed requests and challenge pages remain preserved. No models, bulk archive, OCR or external source code ran. Only two selected BiblIA XML samples and one corresponding image were acquired. No native text statistics or main-holdout evaluation occurred.

## Evidence and readiness

| Complete candidate | G1 identity | G2 human lines | G3 form/uncertainty policy | G4 image linkage | G5 component terms | G6 physical-unit floor |
|---|---|---|---|---|---|---|
| BiblIA mixed BnF/BAV deposit | Pass | Pass | Unknown | Pass, sampled | Unknown | Pass, catalogue |
| Vienna BL Or.10037 | Pass | Pass | Unknown | Pass, retained E038 sample | Unknown | Unknown |

Acquisition readiness requires G1/G2/G4/G5/G6. Interpretation readiness requires all six. Neither complete candidate passes. These are evidence-scoped judgments; independent computation verifies their arithmetic, not paleography or legal certainty. The ten-physical-unit floor is a practical preparation requirement, not a power calculation.

### BiblIA

The [original deposit](https://zenodo.org/records/5167263), version 1.0, identifies 202 annotated images, including 132 BnF and 70 BAV images, with ALTO 4.2 lines and a catalogue. The catalogue contains 94 distinct publisher-supplied library/shelfmark pairs. These support the practical inventory floor; they are not independently resolved custodial identities. Date fields for our two selected samples are blank. Script labels alone do not certify each passage's language.

The first two lexicographic XML paths were frozen from the complete ZIP directory before reading their bodies. They contain 65 and 50 text lines respectively. The first sample's image is 4063 by 4931 pixels, matching its XML. A source-guided full-image inspection localized the two main columns and the first three upper-right lines; the first line lies near the cropped top edge. Marginal/bottom notes remain outside those two annotation regions. This is not an independent reading of all 115 lines or a certification of letter-shape fidelity. The software image counters 42 and 44 are not asserted to be folio numbers.

The [HTR-United catalogue](https://htr-united.github.io/htr-united/catalog.json) names a transcriber and describes the annotated source, supporting G2 documentary status. Its transcription policy refers to the [BiblIA paper](https://doi.org/10.1145/3476887.3476896). The full paper was unavailable through the attempted ACM route (403), so its detailed policy was not read. The model record likewise points to the paper. A raw DBLP response was HTTP 200 but a bot challenge; that payload is not article evidence.

The primary deposit labels the dataset CC-BY-NC-SA 4.0. HTR-United instead records CC-BY-SA 4.0; the original NC restriction is retained. [BnF's reuse guidance](https://www.bnf.fr/fr/faire-une-utilisation-commerciale-dune-reproduction) documents free noncommercial reuse with source attribution. This supports intended local use of the supplied BnF component; BAV component terms remain unverified. The passing component is not silently substituted for the registered mixed-source candidate.

The linked Sofer Mahir repository was pinned separately to commit `0a16ec61ef40fda900ee6f4e7eba9213808ee393`. Its later datasets were not substituted or acquired. Repository documentation does not settle BiblIA's missing unusual-terminal-form policy.

### Vienna

The [workshop repository](https://github.com/HTR-School-Vienna/2025-hebrew) remains at the E038 commit `05848594fd0659a02c9d69d07944edc8863679be`. The original manually corrected PAGE XML and sample linkage remain preserved. Added METS metadata maps 62 exported scan pages from a parent software document declaring 599 pages. No physical folio/recto-verso ORDERLABEL is supplied. This improves file mapping but does not pass the registered physical-identity requirement.

Narrative metadata describes fifteenth-century material; a structured year field is 1500. This is preserved as inconsistent precision, not silently repaired. The guidelines describe a ligature and filler signs but still do not establish unusual-final-form and uncertainty treatment; the referenced keyboard is unavailable.

The [related deposit](https://zenodo.org/records/17920355) supplies a CC-BY 4.0 label, while the repository contains differing licence labels and separately refers image users to custodians. The legacy BL item address redirected to a general collection page; NLI returned 403. [General BL terms](https://www.bl.uk/terms) do not prove an item-specific public-domain or CC label. No new Vienna image or annotation was acquired, and the image-rights gate stays unknown.

## Independent verification and limits

[Validation](../results/E083/v1/validation.json) passed: all 3,779 prior unique hashes; raw body/header hashes and acquisition caps; exact 340-entry ZIP directory; independent standard-library extraction and CRC checks for all five recovered members; catalogue/sample selection; independent DOM line and METS inventories; two Git tree reconstructions and six blob hashes; six ZIP-parser correctness tests.

The 546,198,414-byte archive was not downloaded. Selective ranges preserve the five recovered files and their CRCs; the advertised whole-archive MD5 is **not** verified. One verifier assertion initially compared a cached GitHub tree response's commit ID with a tree hash; the verifier was corrected to use the actual tree hash in commit metadata. No source or result was changed. Raw UTF-8 data also remained unchanged after a console-encoding failure. The range and image acquisition refinements are retained in separate notes.

G3 remains the central scientific gap: documentation must explain what happens to atypical terminal forms, spelling variation and uncertainty. A named transcriber, a Unicode final letter or matching image dimensions cannot answer that. Negative readiness is not evidence against Hebrew, allography or an anagram cipher.

## Next decision

Close this bounded source audit. Do not launch terminal-form prevalence comparisons or loosen gates. Register a separate, training-only conditional final-set feasibility study, preserving witness/spacing/unit alternatives and explicitly allowing the result to be representation-dependent. Inventory assumptions, missing final symbols, historical exceptions and word boundaries must be stated before enumeration. A feasible set will be compatibility only, never language identification.
