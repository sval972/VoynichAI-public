_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR156 — Model metadata retained, admission NOT_READY

19 October 2026. Registration `98f80af0f`, qualified release `b30337303`.

## Plain-language explanation

The earlier README pointed to a model repository but did not identify a fixed
weight revision or a complete preprocessing recipe. We asked whether a single
metadata request would give us exact file locators for a later documentation
review. We retrieved the registered metadata endpoint once, preserved its bytes,
and checked the response and our analysis with separate implementations.

The request returned HTTP 200 and 3,239 bytes. Transfer and scoped provenance
checks passed, but the frozen metadata admission rules returned NOT_READY.
The one allowed reading display therefore contained no admitted source fields.
The raw JSON remains preserved; its contents were not semantically displayed.
The precise failing predicate was not exposed by this frozen projection, so we
do not guess whether a source field was missing or a validator was too strict.

This is not evidence that the model is unavailable, unsuitable or unable to
recognize plants. It is also not evidence of a usable model. Neither registered
positive metadata prediction was established: revision and document/config file
locators remain unadmitted in this scope. Before further source acquisition,
the next useful step is a separately registered offline audit of the admission
predicates on this retained response. It must preserve the original result and
must not quietly turn a changed validator into a passed original experiment.

## Exact scope, checks and result

One exact public GET to https://huggingface.co/api/models/imageomics/bioclip,
HTTP 200, 3,239 retained entity bytes, SHA256
`a214993949ee198afd1152bf2af829087b80ac120ba16e3cb5e8ee12bc8dbe10`.
No redirects, retries, credentials, cookies, alternate source or link following.
Original response/error/transfer records and raw entity
`data/raw/external_methods/LR156/00_entity.bin` retained separately.
Existing ignored-raw policy remains; no Git-clone availability claim is made.

Source-free qualification passed 63 listed checks, 13 unchanged HTTPResponse
framing tests, seven staged driver/checker cases, three real owned process
controls and five actual strict-byte reading-receipt cases. Staged network
responses were synthetic, qualification external requests zero. Unsafe paths,
wrong identities, duplicates, JSON errors, deadlines, missing/failed checks and
corrupted analysis were exercised. All actual owned children ended and storage
guards were clean. The original independent final ran once, before reading.
Selected runtime fingerprints are not a full system/trust-store inventory.
Client EOF records are not strict wire-framing proof or an external checksum.

P0 is `PASS_SCOPED_PROVENANCE`; P1 `NOT_READY`; P2 `NOT_READY_OR_NOT_RUN`;
P3 `NO_MODEL_WEIGHTS_OR_NATIVE_ADMISSION`. The original bounded ASCII projection
was 463 scalars and received a paired COMPLETE reading return. No second view.
This is a completed negative admission result, not a new actual P0 partial;
eleven historical actual P0 partials remain unchanged.

No model file, code, weight, image, dataset, environment installation, training
or inference was requested. No native corpus/image or protected body, feature,
statistic, calibration or evaluation was used. E847's conditional public
or raw-frame identity is established. Separate sources, frozen results, split
logs, LFS policy and historical local commit mapping remain unchanged. No
native language, key, plant identity, meaning or translation is established.

The LR156 route and one-display scope are closed. An offline diagnostic may
explain this failure under a new explicit protocol; it cannot repair the
original gate or authorize a model/native run.
