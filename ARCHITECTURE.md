**Historical record.** Start with the [research guide and glossary](RESEARCH.md) for current scope and [tested commands](EDITION.md) for this edition.

_Edited archive copy. Some lines were omitted. See [edition notes](EDITION.md)._

# Research architecture, version 0.1


## Data flow and contracts

```text
verified primary URL -> original bytes + SHA-256 manifest
                         |                |
                         v                v
                  IVTFF parser       Yale IIIF manifest
                         |                |
                         v                v
                 witness/locus JSONL   canvas inventory
                         |
                         v
                 derived SQLite database
                         |
             frozen folio split + strict view
                         |
                         v
                train-only experiments
                         |
           hashes + controls + results + interpretation
```

1. **Raw layer:** downloads are immutable snapshots, not normalized text. `download_manifest.json` records URL, resolution, timestamp, byte count, digest, and rights status. A changed upstream file needs a new source version, not an automatic update.
2. **Canonical layer:** canonical means a common envelope, not a consensus reading. Each record retains source/witness, alphabet, locus/page/group, source line numbers, exact original lines, raw text, annotations, alternatives, candidate segments/boundaries, and page/effective metadata.
3. **Analysis views:** strict token sequences are derived alongside raw data. Full-locus exclusion avoids promoting a neighboring token into an invented line edge. Generic storage does not imply a valid common alphabet across witnesses.
4. **Storage:** JSONL is the inspectable derived interchange. SQLite indexes `(source_id, locus_id, transcriber)` for local queries. The literature/source JSON registries are the authoritative research catalog; no cloud database is needed. A generated SQLite catalog can be added if queries become cumbersome.
5. **Experiments:** scripts operate on explicit witnesses and splits. Outputs include code/protocol/data hashes and seeds. Local prospective protocols are not externally timestamped preregistrations. Changing a method after results creates a new version.

## Units and uncertainty

A source line, locus, physical line, panel/page, folio, and bifolio are not interchangeable. Wrapped IVTFF source lines are reconstructed. Same-line/title fragments and drawing interruptions are excluded for the current positional pilot. Full image verification remains outstanding; use 'eligible locus edge' where necessary.

`segments` preserve uncertain-space boundaries. Alternative readings remain lists with offsets in the comment-free encoded string; these are not glyph coordinates. Raw inline annotations preserve drawing boundaries even when the derived string maps them to periods. No majority-vote consensus is constructed.

Metadata variables retain their source meanings: `$L` is Currier class, `$H` attributed Davis hand, `$C` Currier hand, `$I` illustration type. Inherited text tags reset at page boundaries. These annotations are observational labels with confounding and uncertainty, not decoded language or topic labels.

## Evaluation isolation

The split hashes physical folio group names; recto, verso, folded panels, and all witnesses stay together. The Rosettes structure plus folios 85/86 share one conservative group. Folios 1 and 2 were inspected for parser formatting and are forced into train with an exposure reason. Actual groups: 47 train, 28 validation, 26 test. These differ from the nominal 60/20/20 hash ranges by chance; do not reroll to improve a result.

Published research already describes manuscript-wide properties, so this is a holdout from project fitting, not a claim that nobody has seen those folios. All structural counts may be used for ingestion QA; text-distribution metrics currently use train only. Bifolio/quire-level dependence remains a limitation and a planned sensitivity for predictive work.

## Model interfaces for the next phase

A mechanism version should expose `fit(train, configuration)`, `generate(seed, layout)`, and/or `score(heldout)` with serialized parameters and configuration. A decoder must also expose fixed unit mappings, input coverage, rejected/ambiguous outputs, and no post-hoc translation repairs. Select mechanisms by joint untuned predictions, not one attractive metric. Keep natural-language, cipher, shorthand, and synthetic generators in the same evaluation harness.

Before neural modeling: validate measurement units, sample-size effects, annotated confounds, simple baselines, and the data split. Use the GTX 1070 only when an identified experiment benefits; no GPU package was installed or model training started. Azure is unnecessary at this scale.

## Current limitations

- This is an IVTFF 2.x reader for the five downloaded standard-identifier files, not a complete validator for every historical/interlinear format. Alternate compressed identifiers and old LSI require a separately tested adapter. Text-tag inheritance is not yet validated for multi-witness interlinear streams.
- Strict eligibility is selective, particularly for ZL. Preserving uncertainty does not resolve it; alternate views and image audit must follow.
- No verified glyph segmentation, image-to-locus coordinates, current TT adapter, or source-language control corpus has been built.
- Cached derived outputs are rebuildable; preserving source version snapshots and checksums takes priority over caching more models.
