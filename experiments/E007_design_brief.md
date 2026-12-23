_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E007 design brief: metadata support and representation audit


## Plain-language explanation

Our models now predict some character patterns better, but that does not tell us whether the same rules apply throughout the manuscript. Different page groups may have different writing styles or different transcription quality. We first need to find out which comparisons the available data can support. If a writing hand occurs only in one illustration section, we cannot separate a hand effect from a section effect just by fitting a cleverer model.

## Proposed scope

Audit only main-training records and their existing metadata. Keep physical folios, pages, loci and witness/source versions distinct. Use the existing E003 eligibility policies and retain excluded records for coverage accounting. Do not inspect validation/test text summaries, fit a classifier, search new mixture weights, or reinterpret a metadata label as language/meaning.

Before outcomes, verify field definitions against the checksum-pinned IVTFF specification and source headers. Existing parsed records have `page_variables` and `effective_variables`; E002 used effective L/H/I. Current source notes identify L as Currier classification, H as Davis hand attribution and C as Currier hand attribution; verify the I section codes and every value actually used. Preserve the distinction between page declarations, locus overrides, unset fields and missing values. Existing mapping notes are in `literature/notes/corpus_sources.md`; they are not substitutes for source-level checks.

Freeze before computing support tables:

1. Page/physical-folio coverage and provenance of every annotation, per witness. Report disagreements across witnesses on shared pages/loci; do not choose a favored label silently.
2. Hand × Currier × section cross-tabs using physical-folio support as well as loci/tokens/characters. Report unknown/absent categories, exclusions and empty cells. Distinguish a folio contributing multiple annotation combinations from independent replicated folios.
3. Five-fold support for every proposed comparison. Predeclare a conservative descriptive support rule (for example at least five folio groups in each compared cell and representation in multiple folds); show exact counts instead of treating the rule as a power calculation.
4. List supported contrasts and contrasts that cannot separate correlated labels. Do not train metadata-dependent models on this audit alone.
5. Only after this support audit, write a separate protocol if examining E006 residuals by strata; those outcomes must not guide which support categories are presented.

## Representation and source work

Alongside the metadata audit, inventory source-backed alternatives to EVA codepoint units and document exactly what each transformation would preserve/change. Do not merge convenient character sequences just because doing so improves a score. Current image adjudications are all unresolved; they cannot serve as training truth. Independent glyph/boundary review and a stronger historical prediction benchmark remain separate requirements.

Review primary positional, copying and glyph-unit literature before calling E005/E006 results new. Preserve bibliographic/version details, distinguish published claims from independently reproduced results, and do not contact researchers or publish without authorization.

## Completion gate

Deliver a reproducible, train-only coverage/support report with a plain-language explanation, source definitions, conflicts/missingness, fold coverage and a finite list of justified next comparisons. A failed support gate is useful: narrow the question rather than assigning causal meaning to confounded metadata. Preserve E001–E006, all main holdouts and original report versions. Estimate CPU/storage before execution; no GPU or Azure is currently indicated.
