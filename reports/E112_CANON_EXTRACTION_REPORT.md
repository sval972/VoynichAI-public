# E112 — Lossless primary Canon XML extraction

Completed 2026-09-30. Primary source0.4.0 only; the old OpenITI conversion remains unchanged.

## Plain-language explanation

**Question:** Can we prepare the new Arabic source without losing where its text came from or hiding editorial changes?

**Approach:** We extracted its structure and every piece of body text while retaining exact positions in the original file. A second program checked those positions and reconstructed the text independently.

**Finding:** All75,354 selected structural elements and140,537 text events passed. Five source books remain distinct. The file contains an explicit addition in a paragraph and an alternative correction in a heading; both readings are retained.

**Limits:** This is a faithful research inventory, not yet model-ready text. Some literal brackets have unresolved meaning, and joining both sides of a correction would produce a false reading. XML fidelity does not certify the printed edition's historical accuracy.

**Next:** Audit which paragraph records can support a declared reading policy, while preserving excluded material and avoiding any training or source split until that policy is frozen.

## Extraction contract and results

[Protocol](../experiments/E112_canon_extraction_protocol_v1.md) and [registration](../data/metadata/E112_preregistration.json). A new extractor adapts E086 infrastructure without altering sealed code. It retains div,head,p,add,choice,sic,corr,lb,pb and milestone elements, exact raw fragments and checksums, namespace-aware paths, parents, attributes and enclosing top-level book paths. Untyped nested divisions remain untyped.

The extracted body has3,985,207 decoded characters. Counts match E111:3,104 divisions,3,103 heads,2,961 paragraphs,2,316 page breaks and62,175 line breaks. Character events cover body text outside paragraphs as well as text within them. Parsed XML newline/entity semantics are explicit; original bytes remain authoritative.

The single add is in a book2 paragraph. The choice/sic/corr is in a book3 heading, with medium correction certainty. Only one paragraph has these captured annotations; that does not mean only one paragraph has editorial uncertainty, because literal bracket notation is not fully encoded as XML elements. Six character events occur inside explicit annotations. The annotation ledger preserves all four nodes and both correction alternatives.

Inclusive text fields are marked model_reading=false. No correction selection, bracket stripping, whitespace normalization beyond XML parsing, line-break repair, cross-version alignment, normalized corpus or statistical split was created. The extraction took about eight seconds on local CPU; no long-running job remains.

## Verification

[Independent validation](../results/E112/v1/validation.json) checks every captured node against a separately built ElementTree, reparses all75,354 raw node fragments and140,537 raw character fragments, verifies exact attributes and inclusive text, and conserves direct-parent and whole-body character coverage. All9,172 prior E111 node-text hashes agree. Eighteen fixtures pass, including Unicode, namespaced paths, quoted angle characters, entities, tails, literal brackets, alternatives, CDATA, empty tags and DTD rejection. All6,836 prior unique artifact hashes remain unchanged.

The production callbacks and verifier tree parser share the Expat engine, so this is independent extraction logic, not independent XML-engine validation. No clinical interpretation, language identification or new Voynich exposure occurred.

[Summary](../results/E112/v1/summary.json), [next design](../experiments/E113_design_brief.md).
