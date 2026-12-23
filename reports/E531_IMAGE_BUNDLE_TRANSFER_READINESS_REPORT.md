# E531 — Range support works; the tiny timing sample suggests a long transfer

The exact pinned public image-object URL supports the requested byte range. HEAD returns200 with the published1,900,695,910-byte length. GET returns206 with exact Content-Range0–1,048,575/1,900,695,910; the saved1MiB payload and SHA256 pass the independent receipt/length/hash audit. No full-object checksum is verified by this partial response, and no archive/image is decoded. [Primary dataset record](https://zenodo.org/records/18827108).

The GET takes about1.23seconds to headers and3.46seconds for the payload. A linear payload-only extrapolation is6,264.55seconds, about104minutes, before request overhead. This is a small-sample estimate, not measured sustained throughput or a completion promise. The full object may be faster or slower; a staged resumable acquisition is needed. Both requests and all headers/timings are preserved. The two storage guards are clean; existing capped-transfer fixtures pass. No GPU/Azure or new native/protected value, annotation or pixel is read.

The1.9GB image source may be needed to verify the exact raster behind E530's frozen f1r/image210/annotation1421 candidate. A separate protocol should retain4MiB completed range chunks with per-chunk hashes, survive interruption without discarding completed chunks, assemble only after complete receipt, and verify published full MD5 plus SHA256. Keeping chunks and assembled raw archive requires about3.8GB plus limited partial/selected-file overhead; current D free space is about193GB. Raw large binaries can remain in the already ignored project data folder with tracked code/receipts/manifests rather than duplicating them in Git.

Before starting that long run, notify the user to keep the machine on, give an uncertain duration range and storage footprint, and describe checkpoint/stop/resume behavior. A mixed compressed archive is source preservation only: protected/refused IDs remain excluded from pixel decoding, even after transfer. Actual TIFF identity/dimensions/orientation and any view require another frozen gate. No long download has started in E531.

## Plain-language explanation

**Question.** Can the large original-image package be downloaded in pieces and resumed?

**Approach.** We requested its headers and just the first1MiB, preserving the response without opening its pictures.

**Findings.** Piecewise transfer works. This small sample suggests roughlytwo hours for the whole package, but speed may change.

**Limitations.** We have not received or verified the whole archive, and a one-megabyte timing sample is uncertain. This gives no character or translation evidence.

**Next step.** Start a separately registered download with small durable checkpoints after notifying the user, then verify the full source before accessing any permitted picture.
