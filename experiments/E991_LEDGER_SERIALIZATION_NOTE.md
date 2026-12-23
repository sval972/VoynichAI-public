# E991 pre-source lossless ledger serialization

22October2026 UTC, before implementation qualification or source decoding.
The registered canonical ASCII JSONLnumeric/hash ledger is stored losslessly as
deterministic gzip (empty filename, mtime0). The96MiBledger cap applies to its
complete uncompressed canonical bytes. Each actor retains its own gzip file,
compressed/uncompressed sizes/hashes and a separate completion receipt written
only after full input EOF/count/frame checks. A missing receipt marks a partial
ledger; no truncated/partial ledger is a complete certificate.

The controller compares COMPLETE decompressed canonical bytes, verifies CRC and
both compressed/uncompressed receipt bindings; hashes alone are insufficient.
Mechanical JSON/gzip writing is shared, scientific parsing/distances/annotation
maps/universal algorithms remain separate. No source text or coordinate list is
human displayed. This compact container does not change scientific rows, costs,
thresholds, source versions or censoring, and never recompresses original sources.
