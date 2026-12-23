# E022 v2 storage recovery

Registered 2026-09-19 after v1's I/O exception and before v2 execution.

## Plain-language explanation

The statistical controls passed, but a local compressed-file write failed before the full study completed. The original partial output and exact code are preserved. We repeat the same study in a new folder, assembling compressed donor bytes in memory and writing each file once.

No source, eligibility, token rule, support threshold, endpoint, seed, reference count or interpretation changes. No outcomes are selected or dropped. v1 completed the synthetic controls and eight native configurations, then stopped during ZL uncertain-join EVA with Windows `OSError: [Errno 22] Invalid argument` inside gzip writing. The precise system cause is unresolved. This is a storage failure, not a failed statistical gate.

All v1 files and original scripts are hashed in `results/E022/failed_v1/failure_manifest.json`. Canonical rerun outputs go to `results/E022/v2`; v1 is never overwritten. Independent verification will compare every complete v1 configuration numerically with v2 and check the entire preserved failure manifest. Changed gzip container bytes need not match across storage implementations; uncompressed donor sequences must. Research protocol remains `E022_similarity_protocol_v1.md`.
