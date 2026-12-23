# E562 — Complete single raw f1r source preserved before pixels

The fixed MB450RB_001 resource is now local:100,298,989bytes, SHA256 `507c8729417afac7579b183fea3badf79ac90a33f4851acb90f300f33d02b2e8`. All12contiguous conditional HTTP206 ranges agree on source length and Last-Modified; response coordinates and lengths match exactly. The initial65,536bytes match the separately frozen E560 prefix. P1 passes. The prior first-directory fields remain identical, and one declared pixel strip ends exactly at the HTTP total; P2 packaging passes. This does not establish page content, band meaning, calibration or character identity.

The notified transfer completed in roughly35seconds, under the ten-minute bound, with one request at a time and no retry. Every8MiB-or-shorter checkpoint and receipt remains. Complete raw file plus chunks use about200MB. No full-file checksum was published by the source in this scope: our computed checksum is a local integrity identifier, not independent external checksum certification. Conditional resource requests, complete coordinate/length accounting, prefix agreement and independent local reconstruction are the stated safeguards.

Ten unchanged source-free range-integrity fixtures pass. Outputs were frozen before an independent audit compared every chunk byte with its full-file offset, recalculated full SHA256/MD5, checked all request conditions/headers/ranges and verified prefix/strip extent. No TIFF pixel or PDF figure was decoded; no manual view or other page/band was opened. Physical disk guards are clean. Large binaries stay local and Git-ignored; metadata, analysis code and reports are committed.

## Plain-language explanation

**Question.** Can we preserve the selected original optical image reliably before studying its marks?

**Approach.** We downloaded one file in small checked pieces and independently compared those pieces with the assembled file and earlier saved header.

**Findings.** The complete100MBfile is available and its pieces agree. The transfer took about35seconds, faster than the conservative estimate.

**Limitations.** This checks file integrity and packaging. We have not yet opened its pixels, verified where the page lies in its frame, or learned any letter meaning.

**Next step.** Qualify16-bit image handling, then compare the fixed frame against the existing Yale f1r scan using a frozen geometric method. Only a checked map can justify transferring an existing ambiguous-mark location.
