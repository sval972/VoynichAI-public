# E951 — Local raw-source retention and Git inventory qualification

21 October2026. Operational addendum; no new source reading or experiment.

## Plain-language explanation

**Question.** Why did the closure staging helper stop at the downloaded PDF?

**Approach.** Check the existing ignore and LFS rules, the original sealed inventory,
source checksum and Git tracking status without changing any source bytes.

**Finding.** data/raw/external_methods/E951/entity.bin is deliberately ignored,
untracked and has no LFS filter. Its1792699bytes remain inside the project, SHA256
edb32371e7eb8d16d001a50ecdc788d468b337c1d342959532f4f70c0f7f556b.
The original manifest includes it in its artifact inventory field named
tracked_artifact_paths. That field does not establish actual Git tracking.
This additive notice qualifies that inventory; original seal/report remain unchanged.

**Limitations.** A clone alone will not contain this raw source. Local checksum
preservation does not prove remote availability or independently authenticate it.
No force-add, new LFS rule, source copy, re-download or ignored-work deletion occurs.

**Next step.** Commit the scoped report/provenance/code and preserve the ignored
raw PDF locally under its existing checksum. A separate staging-helper version
permits only this explicit hash-bound local-source omission; other ignored paths
still refuse. E951's negative combined result and ancillary prefix-repeat breach
remain unchanged. No new native data/holdout use or decipherment follows.

Authoritative operational notice:
data/metadata/E951_ignored_raw_source_retention_notice.json.
Original manifest results/E951/report_artifact_manifest.json unchanged.
