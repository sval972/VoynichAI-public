# E799 pre-data implementation details

The reused E784 byte gate checks a PDF header, not its trailer; E799 additionally
requires the retained bytes, after ASCII whitespace only, to end in %%EOF. This
is still not a valid-container claim; strict parsers follow the independent byte
audit. Metadata digests remain literal expected strings, without source rewriting.
Size validation canonicalizes decimal text internally before bounded conversion,
preserving the raw string (including any leading zeros).

The new owned-process helper retains raw stdout/stderr bytes, UTF8-validity flags,
launch/terminal receipts and PID. It kills/waits on timeout/finally and runs with
project-local TEMP/TMP/cache and no inherited PYTHONPATH/PYTHONHOME. This helper
is source-free qualified on success/failure/timeout before acquisition. Parent
guard termination can still require ending a recorded owned child; never claim
a host-wide inventory or restart solely after an observation timeout.

Challenge checks are conservative ASCII keyword/status controls, not a universal
bot-page diagnosis. Inspect only the first64KiB for those byte patterns; an
ordinary qualifying redirect may have an HTML body. Final PDF transfer, metadata
hash and trailer gates remain mandatory. No credential/challenge bypass or retry.

The final identity gate uses only HIGH-confidence visible literals for each of
the three required roles. Lower-confidence readings remain in observations but
cannot turn an unclear identity into PASS. Intent receipts precede manual views;
they are not themselves proof a tool displayed the image. Single-observer
attestations and separately implemented schema checks do not certify Latin
transcription or provide independent human review.
