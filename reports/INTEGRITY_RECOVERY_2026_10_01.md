# Preserved artifact recovery on 2026 10 01

The session's initial preservation check found four byte mismatches in older sealed artifacts. Their observed damaged bytes were copied into a dedicated local audit folder before recovery. Two tracked JSON files were restored from exact Git blobs; two untracked configuration caches were restored from independently sealed copies with the same expected checksums. Every recovered file now matches its original seal. No experiment was rerun and no source version changed.

## Plain-language explanation

An automatic check caught damage in four old files. One result file had a zero-filled tail, and two small configuration files were entirely zero-filled. We kept copies of the damage, then recovered the original bytes from verified backups. All6,878 sealed artifact checks now pass again. The cause is unknown; the record does not attribute it to any person, program or storage device. Research can resume using the preserved original results.

Initial scan, recovery record. The recovery record identifies each backup, expected/observed hash and recovery source. Exact damaged snapshots are retained locally. An initial recovery attempt stopped when it encountered an untracked cache file; its earlier verified restores were preserved and the remaining files recovered from checksum-identical copies.
