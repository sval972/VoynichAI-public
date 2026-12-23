_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E532 — Bounded same-process transport resumption

14October2026 operational extension, no research input change. v1/v2 frozen downloaders and every attempt/partial/checkpoint preserved. v2's1MiBrequests progress but transient TLS/read timeouts and short206bodies interrupt it. Six source-free fixtures qualify a strict retry classifier: only recorded URLError/TimeoutError/SSLError or exact CHUNK_LENGTH_REFUSED under NETWORK_RANGE_OR_INTEGRITY_EXCEPTION may resume. Do not retry unexpected header/range/checksum/source/assembly/storage errors or explicit stops.

Run the unchanged frozen v2 script via runpy in the SAME guarded process, not an orphanable transfer subprocess. It retains its lease, prefix/file hashes, strict response validation and fsync checkpoints. Each retry writes a new immutable v2attempt. After progress, wait10seconds; after no progress wait30/60seconds and stop after3consecutive no-progress attempts. Max80attempts and4hours global phase. A daemon timer creates the shared stop marker exclusively at deadline, never overwrites a human marker; unchanged downloader stops after its current range. Leave deadline marker in place and record ownership; do not auto-clear any stop. Thus active network read may finish beyond4hours, bounded by the existing socket/read and downloader limits; no new request follows the marker. No internal code/limit mutation or parallel requests.

