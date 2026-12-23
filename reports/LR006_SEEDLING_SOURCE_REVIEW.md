# LR006 — The cited historical corpus source is now located

2026-10-04. Documentary follow-up to LR005. This improves source availability; it is not a language identification or decipherment.

## Main finding

The 2016 Hebrew-proposal paper says its multilingual benchmark was adapted from Emerson and colleagues'2014 SeedLing project. That project's published repository contains a UDHR archive at a commit dated before the Hauer–Kondrak code release. The same archive object remains present at the later head. We have inspected repository metadata and documentation, not downloaded or decoded the translation archive. Exact reproduction still needs the original380selected files, eight exclusions, preparation/splits and native Currier input. [Hauer–Kondrak paper](https://aclanthology.org/Q16-1006/), [SeedLing repository](https://github.com/alvations/SeedLing).

This is a more direct source lead than the later Unicode/XML repositories screened in LR005. Its bounded conclusions remain intact: the Hauer repository itself omits the data, and the original curated inputs have not been recovered. The old reports are preserved; this report adds the newly traced source.

## Paper and source preparation

Emersonetal2014, *SeedLing: Building and Using a Seed Corpus for the Human Language Project*, appears in ComputEL2014, pp77–85, DOI10.3115/v1/W14-2211. We reviewed the full nine-page text and visually checked the relevant table, methods and repository-citation pages. Table1 reports UDHR coverage of352languages,46families,640,588tokens and5.2MB. The methods describe Unicode plain-text files with four metadata lines followed by translated text, sentence segmentation and ISO639-3 labels; they explicitly distinguish multiple orthographies. These statements describe their preparation, not a normalization rule newly applied by us. [Official paper](https://aclanthology.org/W14-2211/).

The already preserved Hauer methods report380benchmark languages and eight formatting exclusions from the source set. Our inference is that translation files, orthographic variants and base language codes may be different counting units. The current evidence does not identify which explanation reconciles the counts. Do not silently treat352,380 and a possible388source files as interchangeable.

## Version-pinned archive lead

| Metadata | Value |
|---|---|
| Historical repository commit | 15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d |
| Historical commit date | 2016-02-01 |
| Later repository head | 8b7ed1cfd162982672a9eb3885e1b4b8794904de |
| Later head date | 2018-02-09 |
| Archive path | seedling/data/udhr/udhr-unicode.tar |
| Archive bytes in both trees | 5,457,920 |
| Git blob SHA1 in both trees | 2696bc9792fae0d0db2d2d039c89a6f790c74ef4 |

Both recursive trees are nontruncated and identify the same blob and size. The archive's actual downloaded bytes are not yet qualified; equality here is repository-object metadata. The pre-release date makes it a plausible source candidate but cannot prove the researchers used that particular object. [Historical source tree](https://github.com/alvations/SeedLing/tree/15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d).

The inspected udhr.py interface explicitly groups filename suffix variants under a base language identifier. Its document iterator likewise removes the underscore suffix. We did not execute it. It also extracts archives into a generic temporary directory, so we will use our own bounded header-only inspection insideVoynichAI instead of adopting its extraction behavior. The code helps specify a source-unit question; it does not establish semantic equivalence or independent examples. [Pinned interface](https://github.com/alvations/SeedLing/blob/8b7ed1cfd162982672a9eb3885e1b4b8794904de/seedling/udhr.py).

## Research-plan change and unresolved gates

The next step is now E192 source qualification of a concrete pinned historical archive, rather than immediately substituting a newer collection. Register the contract before downloading it. Check raw SHA256 and Git object identity, inspect headers with two checked parsers, inventory names/sizes/duplicates, and leave every translation payload quarantined and unparsed. Test the proposed count reconciliation without treating agreement as proof of exact reproduction.

After qualification, separately register corpus roles and transformations before reading text. Preserve all variants and uncertainty, identify the original eight exclusions if possible, and distinguish literal file IDs from languages or independent documents. Reusing one translated declaration does not provide independent historical prose. A future classifier study must retain the positive E061 rankings and its failed acceptance gates; finding source data does not rescue an outcome-selected threshold or authorize guessing the manuscript's language.

No researcher contact, publication, Azure resources or external code execution occurred. E191 remains active under its fixed training contract.

## Verification and exposure

Nine source HTTP responses are successful and preserved with URLs, timestamps and SHA256. The official PDF has nine pages; text extraction and the three inspected page images have hashes. Full-paper reading exposes the published Fijian and Yimas interlinear worked examples as documentary discovery material only. No ODIN, Omniglot, Wikipedia or UDHR corpus data files were acquired. The old source/Hauer/held-out exposure records remain unchanged. Any future use of those worked examples must be labeled previously seen.

## Plain-language explanation

**Question.** Can we find the specific source collection behind the Hebrew study, rather than use a modern replacement?

**Approach.** We followed the paper's earlier citation and checked the cited project's version history, methods and archive metadata.

**Findings.** We found a promising historical archive in the cited project. It was present before the researchers released their code, and the archive object is unchanged in the later version. This makes a closer reproduction possible to investigate.

**Limits.** We have not yet inspected the archive's contents or proved it is exactly what the researchers used. Their selected files, exclusions and preparation remain uncertain. This discovery provides research material, not a reading of Voynich.

**Next step.** Verify the archive and list its contents without reading the texts. Then freeze how those texts will be assigned and processed before any new language experiment.

[Scope](../literature/notes/LR006_seedling_scope.md), HTTP manifest, documentary inventory, [earlier review](LR005_LANGUAGE_SOURCE_AVAILABILITY_REPORT.md), [archive design](../experiments/E192_design_brief.md).
