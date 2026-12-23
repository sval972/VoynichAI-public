_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E714 — Fixed-leaf acquisition stopped before visual interpretation

16 October 2026. Caption readiness NOT READY. No plant, label, species or
Voynich word was visually identified in this attempt.

## Plain-language explanation

**Question.** Can we inspect the previously selected historical leaf and read
its caption while keeping uncertain letters and object associations explicit?

**Approach.** Request only the two registered sizes of that exact image and
verify their dimensions before opening the fixed views. Preserve failures.

**Finding.** The small overview arrived correctly. The full-resolution
connection ended before its transfer completed. The workflow therefore
stopped before looking at either image. No caption-reading result exists.

**Preservation problem.** The network library reported that it had partial
bytes, but our downloader lost those bytes when handling the exception. The
failure message and response headers are saved; an empty placeholder is not
the missing image and must not be described as preserving its partial content.
The valid overview is preserved separately.

**Limitations.** This is an acquisition failure, not evidence that the writing
is unreadable, the source is unavailable, or the plant cannot be identified.
It is not a physical disk fault. No extra image, crop or plant was selected.

**Next step.** Qualify byte-preserving download error handling before another
source acquisition. Any later attempt at this exact asset must be a separately
registered technical acquisition, preserving this failure and the originally
selected leaf and view budget. It cannot be presented as E714 succeeding or
as an additional visual search for a favorable plant.

## Fixed source and actual request outcomes

The [protocol](../experiments/E714_EGERTON_FIRST_LEAF_CAPTION_PROTOCOL.md) and
registration precede all source pixels. LR094 had selected the unique
`f.106v` canvas at index219 from Egerton747's owner-linked manifest. Both
registered image requests returned HTTP200/image-jpeg headers.

| Request | Actual outcome | Retained bytes |
|---|---|---:|
| Declared 706×1024 overview | Valid JPEG, expected dimensions and RGB mode | 137,052 |
| ImageService2 full-resolution route | IncompleteRead exception reports 1,654,784 bytes before interruption | 0 |

The successful overview SHA256 is
`ef3b64746fb8544c4f6afec958cb9707c75f5b9c0aa44ce60a64b7e6d5f37931`.
The full-request placeholder has the empty-file SHA256; it is neither a full
image nor a retained partial image. The failure's cause beyond the incomplete
read is unknown. A server's successful status does not establish successful
payload delivery. The original filename, headers, status and exception remain
unchanged in data/raw/external_images/E714/ and results/E714/v1/.

## Protocol compliance and audit scope

The two-request cap was respected. Eight geometry/source-pixel fixtures passed
before acquisition. No image was opened for visual analysis, no derivative
crop was produced, no caption query or name inference was made, and no retry,
alternate URL, new resolution or new leaf was fetched. The acquisition guard
closed normally after17.033seconds with no physical Disk154/NTFS140 events.

The raw-preservation requirement was **not fully met** for the failed request:
the downloader catches the incomplete-read error but does not save its partial
payload. Those bytes cannot now be reconstructed from the empty saved file.
This original code and failure remain frozen; no later repair may overwrite
them or retrospectively claim retention. Source-preserving error handling is
required before further acquisitions. No new request is part of this audit.

The independent mechanical audit verifies both URLs and file hashes, the
overview's decoded dimensions/pixel hash, the exact failed receipt, absence
of derivatives/views, and the preselected source canvas. It explicitly records
the loss and failed acquisition gate. It cannot verify missing image bytes,
crop pixel identity on a nonexistent full image, or any literal reading.

The source's qualified usage statement remains as recorded by LR094. No new
rights/publication conclusion follows. No new native or protected text, GPU,
Azure, package installation, reset, contact or publication was involved.
E714's acquisition and visual scope is CLOSED with zero views and no scientific
reading outcome; the preserved failure is part of the research record.
