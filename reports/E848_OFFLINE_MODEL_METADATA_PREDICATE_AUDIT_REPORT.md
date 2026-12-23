_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E848 — Metadata rejection diagnosed; explicit exploratory revision only

19 October 2026. Registered `ef779dbb3`, qualified release `256621461`.

## Plain-language explanation

LR156 successfully retained model metadata but its frozen validator rejected
it. We registered a separate offline audit before examining the failure in more
detail. The question was whether a routine administrative filename beginning
with a dot had caused the rejection. We fixed one revised rule in advance:
permit one leading dot before a letter or number, while still rejecting unsafe
paths, empty components, traversal and duplicates.

That prediction held. The sole original failed condition was the filename
component rule. File index 0 was `.gitattributes`. All other metadata conditions
passed. This was an overly restrictive rule in our validator. Two separately
written implementations agreed on the diagnosis and on the metadata produced
under the explicitly changed rule. They used the same retained source, so they
are not independent source witnesses.

The exploratory record identifies model repository `imageomics/bioclip`, foreign
revision `ce901ab3c6a913f9e9ef94ce6d27761069f4f01c`, eleven listed files, and
two root documentation/configuration candidates: `README.md` and
`open_clip_config.json`. It also records `open_clip`, an image-classification
task label and a `mit` card metadata label. These are source metadata assertions.
They do not establish actual file contents, complete weight/data terms,
training-set independence, historical-drawing accuracy or a botanical identity.

The original LR156 NOT_READY result, code, protocol, final, report and seal are
unchanged. E848 is an explicitly exploratory validator revision after that
failure; it does not retroactively make the original experiment pass. No new
network request was made and no model file was opened. The next justified step
is a separately registered review of the README and configuration at the exact
foreign model revision. Only after a reproducible recipe and a fixed historical
control design exist should a model download or run be considered.

## Exact fixed input and diagnostic result

The source is LR156's known 3,239-byte retained entity,
`data/raw/external_methods/LR156/00_entity.bin`, SHA256
`a214993949ee198afd1152bf2af829087b80ac120ba16e3cb5e8ee12bc8dbe10`.
History index UNKNOWN did not establish first use; manual LR156 records
established this exact dependent source. No new or pristine witness is claimed.

All twelve fixed predicates were reported; only `ORIGINAL_COMPONENT_RULE`
failed. The revised per-component rule `[.]?[A-Za-z0-9][A-Za-z0-9_.-]*` passed,
as did identity, optional modelId agreement, public status, foreign revision
shape, gated value, sibling count/type, ASCII/length bounds and uniqueness.
Original bad-name indices `[0]`. Original LR156's independent negative result
was recomputed unchanged in the new original final audit.

The eleven source file locators were `.gitattributes`, `README.md`,
`examples/README.md`, `examples/zero_shot.py`, `merges.txt`,
`open_clip_config.json`, `open_clip_pytorch_model.bin`,
`special_tokens_map.json`, `tokenizer.json`, `tokenizer_config.json`, `vocab.json`.
No locator was followed. Foreign model GitOID is not a local VoynichAI commit;
it was not remapped through the local historical commit map. No signed lineage
or fixed file-byte/weight checksum is established from this API assertion.

## Verification, exposures and gates

45 listed source-free checks passed, including filename attack/boundary cases,
root mutations, malformed JSON, metadata field/display caps, an actual two-child
branches. Three real owned success/failure/timeout controls and five actual
strict-byte reading-receipt cases passed. Synthetic process receipts are marked;
they are not real source or network acquisitions. Qualification network calls 0.

Freeze bound 99 code/test/guard artifacts and one selected executable; original
independent final passed scoped provenance with 124 bound paths. Actual producer
and reference children ended, guards were clean. One original 1,870-scalar ASCII
projection was fully read and paired COMPLETE. No second display, raw-body
semantic dump, source command or link execution. The closure separately verifies
post-final reading records, final ownership/guard and original bindings.

- P0: `PASS_SCOPED_PROVENANCE`, 124 bindings.
- P1: `PREDICATE_DIAGNOSIS_ONLY`.
- P2: `EXPLORATORY_METADATA_UNDER_EXPLICIT_CHANGED_RULE`.
- P3: `NO_MODEL_OR_NATIVE`.

Code independence checks do not independently establish source truth. Selected
executable hashing does not inventory the full environment. This engineering
diagnostic is not a plant-classification experiment, model recommendation or
legal/use-permission conclusion. Eleven historical actual P0 partials unchanged.

No native corpus/image, reserved body, feature, statistic, training, calibration
flags and exclusions persist; raw frame identities remain unverified, no
pristine claim. Separate witnesses, raw checksums, uncertainty, frozen results,
split logs, LFS policy and closed scientific scopes remain unchanged. No native
language, cipher family, key, meaning or translation is established.
