# E737 — Exact corridor archive admitted for later documentation review

16 October2026. P1/P2/P3 pass. Source: Rubén Molano Gómez,
[corridor-study package, Zenodo22023334](https://zenodo.org/records/22023334),
advertised version1.0.0. Archive contents remain opaque; this is not replication.

## Plain-language explanation

**Question.** Do we have the exact research package advertised by the new study,
and can we inspect its documentation without opening manuscript data?

**Approach.** Download one fixed archive, compare its published checksum, inspect
only its directory headers, and select documentation by names before reading it.

**Finding.** The3220021-byte archive matches the published MD5. Its88 entries
pass the registered header checks. The fixed selector chooses a README and a
license. No validation document meets that selector; no substitute is chosen.

**Significance and limits.** We can now review exactly identified documentation.
We have not inspected any file inside the archive, so no annotation, image,
measurement or reported result is verified. Downloading a file that contains
protected manuscript material does not authorize using that material.

**Next step.** Separately extract and review only the two selected documents,
preserving their bytes and checksums. Use their stated methods to decide whether
a later training-only evidence question is ready.

## Integrity and scope

One public GET, no retry, fallback or redirect. The registered URL was explicitly
constructed from the record and filename; its response matches the advertised
object. Raw response, HTTP receipt and qualified entity/error preservation are
retained. Published MD5 is7434a89a2dbc5f87ad554f4e48f67983; local SHA256 is
587fd963f1e507712b3b4d0add5f25ddb00a85ad89d0fcc9108a22851cefa597.
The SHA256 is a locally computed integrity label, not a separately published hash.

The central directory declares5565225 uncompressed bytes in88 entries. Names,
types, sizes, compression, flags and offsets pass the original bounds. These are
header declarations. Member CRC values were not replayed, data not decompressed
and archive members not extracted. No corpus or physical-label truth follows.

Selected documentation, frozen before any member-content read:

- Zenodo_Reproducibility/README.md
- Zenodo_Reproducibility/LICENSE.md

V1 stopped before making any GET: synthetic ZipInfo fixtures omitted CRC, and
Windows filename normalization exposed a raw-name validation issue. The additive
v2 checks orig_filename and adds backslash/NUL regressions with complete fixtures.
All14 fixtures pass. The original code/tests/failure log remain unchanged; the
network allowance was still unused when corrected code was frozen.

An independent binary parser, importing neither zipfile nor producer helpers,
reconstructs the EOCD and all88 central-directory entries and independently
replays path/type/size/selection checks. The audit passes. It does not validate
member contents or every ZIP feature. The v1 guard's logical failure and both
successful v2/audit guards show no physical storage event. Acquisition/qualification
took52.16seconds including network wait; no unattended long job, GPU, cloud,
protected-content read, contact, publication or reset redemption.

[Protocol](../experiments/E737_CORRIDOR_ARCHIVE_PROTOCOL.md) ·
[Independent audit](../results/E737/v2/independent_audit.json) ·
Preserved pre-network failure.
