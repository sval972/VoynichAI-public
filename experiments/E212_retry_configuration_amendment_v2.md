_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E212 — Retry-configuration correction v2

2026-10-04. Original v1 run failed before its first encoder body with KeyError: MAX_BIGRAM_RETRIES. Preserve v1 prereg/code, models, messages, exposure, failure and guard/log. No encoder/decoder result exists in v1; empty directories verified. This is a setup failure, not a cipher or storage result.


Create separate v2 helper/runner/verifier and v2 results/prereg; original files stay untouched. Add two source-configuration fixtures explicitly checking v1 whiletrue and v2 named cap; all42 previousfixtures continue (44total). Freeze v2 registration before encoder/decoder outcomes; probe/source features already exposed in v1, explicitly exploratory. Require v2 source roles, counts, weights, source-fit provenance, messages, visit/shortage ledgers to reproduce v1 bytes exactly before any original encryption.

