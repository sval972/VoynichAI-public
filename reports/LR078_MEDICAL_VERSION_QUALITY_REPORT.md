_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR078: medical source metadata documents cleaning, not measured accuracy

## Plain-language explanation

**Question.** What do the source's own notes tell us about the medical text we
downloaded, and what would we need before using it as a comparison corpus?

**Approach.** Obtain the exact version's metadata, preserve every line and inspect
its provenance and editing notes. Do not change the text or extract a dictionary.

**Findings.** The notes describe a 2023 cleaning operation that removed editorial
material and link to the earlier text. Several other fields still contain
template placeholders. The version identifier matches our selected source.

**Significance.** We can prepare a comparator of this particular digital text
with explicit limitations. We cannot treat its spelling, word boundaries or
catalog flags as certified medieval writing or a measured error-free transcript.

**Limitations.** No collation to page images, named annotator/date certification,
complete provenance trail or item-level rights conclusion is established here.
The earlier text is a related version, not an independent test source, and was
not fetched. No new word inventory, language score or native comparison.

**Next step.** Register a lossless text reader and assign the work an explicit
external DEVELOPMENT role before lexical inspection. Preserve markup and byte
offsets, document the proposed word boundary rules, and keep the existing fitting
dictionaries fixed. A later experiment must separately admit any new word list.

## Documentary observations and retained uncertainty

The 849-byte YAML contains ten literal field blocks. Its URI matches
`0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1`. Length fields reproduce
catalog values; they are not newly measured word/token counts. The source
notes identify cleaning and a pre-clean link. The annotator/date fields are
placeholders; based/collated/link fields contain template entries. Primary and
cleaned labels do not establish accuracy. These are documentary observations,
not an independent assessment of editorial success.
[Exact version metadata](https://github.com/OpenITI/RELEASE/blob/master/data/0646IbnBaytarAndalusi/0646IbnBaytarAndalusi.JamicLiMufradat/0646IbnBaytarAndalusi.JamicLiMufradat.JK009278-ara1.yml).

Inference: source-specific private comparator preparation can proceed under a
separate declared protocol that keeps these limitations. This phase makes no
corpus admission or licensing/legal recommendation. A specific digital
comparator is not evidence that Voynich is Arabic or names these medicines.

## Exact route, format correction and audit

One ordinary GET of the exact previously listed version page, followed by the
Raw link actually advertised there. One logical YAML fetch uses two standard
HTTPS hops,302 then200, verified TLS; no retry/auth/bypass. The missing local
environment receipt creates only that parent; original failed guard retained.

The first literal-block parser requires hash padding after a field name; the
actual ANNOTATOR key has none. Preserve its eight passing fixtures and real-file
refusal. A v2 derivative accepts padded and unpadded keys, adds a ninth fixture
and retains all source bytes. Its initial derivation also stops on a static
replacement-count assertion (expected four, actual three); the separate v2b
continuation preserves earlier derivatives and completes the correct auditor
before any v2 analysis. No source, field value, criterion or HTTP request changed.

All nine v2 fixtures and independent byte-span/receipt audit pass. Exact field
blocks include multiline continuations, URLs, whitespace, duplicate-key capacity
and original line endings. This is a limited flat OpenITI format inspector,
not a general YAML loader; no metadata object construction or source execution.
YAML SHA256: `eae0404f1fd75e13e0c6af71bddaeb384a3df6a04671dc4b8d1d35b946a5d2fa`. Mutable route bound to actual bytes.

All successful guards terminate cleanly; original logical failures show no
physical disk event. Existing source body, dictionaries, splits, closed image
gates and E650 running controls remain unchanged. No GPU/Azure, contact,
publication or reset.

[Scope](../literature/notes/LR078_exact_version_metadata_quality_scope.md),
literal blocks,
independent audit.
