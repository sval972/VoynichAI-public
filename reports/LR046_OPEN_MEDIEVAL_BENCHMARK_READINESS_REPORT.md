# LR046 — Open medieval benchmark readiness

## Decision

**D1 DOCUMENTED; D2 PARTIAL_DOCUMENTARY; D3 READY_AS_STATED for a separately frozen acquisition probe; D4 NOT_ESTABLISHED.** CATMuS offers a public primary route with stated CC BY 4.0 licensing. No dataset was acquired or labels analyzed here. Metadata readiness is not a release verification, legal warranty or recognition result.

## Primary sources

**Dataset card summary.** The authors describe a multilingual historical line-image and transcription collection, compiled from several projects with named annotators. Images and text occupy separate columns. The card states CC BY 4.0 in its metadata, describes an optional within-manuscript split column, and acknowledges uneven language/century coverage. The current repository also has train, dev and test directories, so those directory roles must not be equated silently with the optional column. Exact label conventions and acquired-release schema require checking before a pilot.

[Dataset card](https://huggingface.co/datasets/CATMuS/medieval/blob/main/README.md). Source-stated totals are documentary only, not imported statistics. No language frequencies, labels, alphabet or images were inspected from dataset files.

**Repository and training-list summary.** The public tree advertises manuscript-named Parquet files and a README download route. The first displayed training file is a roughly 35.5 MB Castilian thirteenth-century source file. An accessible listing is not proof that its binary download succeeds or that all of its rows share one split role.

[Repository tree](https://huggingface.co/datasets/CATMuS/medieval/tree/main), [training listing](https://huggingface.co/datasets/CATMuS/medieval/tree/main/train). Preserve the exact first filename `L-Cas.C-13.S-Sem.Paris__BnF__esp__480.H-84129.Part-0.parquet` and its displayed blob link. No other manuscript was selected by its text or visual appearance. Listings are paginated and were not an exhaustive inventory.

**Dataset provenance page summary.** The authors list versioned contributing datasets and distinguish reorganized, augmented and rescaled material. Their harmonization process and conversion tables matter for reproducing the release; the underlying source versions should remain distinguishable.

[Author dataset documentation](https://catmus-guidelines.github.io/datasets.html).

**General-principles summary.** CATMuS uses graphemic transcription rather than representing every handwriting variation. It retains letters and abbreviation signs but groups some visual forms, acknowledges subjective sign distinctions and evolving conventions, and excludes decorative elements from transcription. Unicode and documented specialized signs are part of the annotation approach. Labels therefore represent a declared abstraction of handwriting, not intrinsic segmentation or a recovered codebook.

[Author general principles](https://catmus-guidelines.github.io/html/guidelines/en/generalites.html). The web return incidentally included teaching transcriptions. They are retained as documentary exposure, were not separately analyzed or copied into features, and cannot be claimed pristine if reused later. No example image was requested or viewed. This limitation is distinct from native and future benchmark protected-label exposure, which remains closed.

## Limits and next experiment

One query and five opens/clicks; zero finds, ordinary requests, downloads, PDF reads, views or external code. The conditional second query was unnecessary. Three raw tool returns retain all versions and advertised links. No registration, identity disclosure, agreement signing, source contact or access bypass occurred.

Register a bounded metadata/acquisition experiment before requesting the selected training file. Fetch release documentation and its exact advertised file metadata, bind a repository revision where available, retain the binary without decoding text/image columns, and check storage and available local Parquet tooling. Freeze row-role allocation and exposure policy before opening labels. If row identifiers or split metadata cannot support the declared partition, stop that route without choosing a better-looking manuscript. Preserve raw transcriptions; any derived normalization must be separately versioned. A CPU pilot precedes GPU work.

No claim about Voynich glyphs, Hebrew, a native language or decipherment follows from this source review. Known-script recognition tests visual generalization, while the native key and meaning remain separate unknowns.

## Plain-language explanation

**Question.** Is there an openly accessible collection of real old handwriting that can test our reader?

**Approach.** I checked the authors' dataset pages, file list and transcription rules, without downloading examples.

**Findings.** A useful collection and a small first file are advertised. Its transcriptions intentionally simplify some handwriting differences, which we must remember when scoring results.

**Limitations.** Downloading and reading the data have not happened yet. Accurate familiar-script recognition would not translate Voynich.

**Next step.** Preserve one source file, separate development material from protected evaluation material, and run a modest local pilot with labels opened only under that frozen policy.
