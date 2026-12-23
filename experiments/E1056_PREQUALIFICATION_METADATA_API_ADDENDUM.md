# E1056 prospective metadata-instrument clarification

Before formal qualification, freeze or actual source parsing, an owned probe found
that PyMuPDF1.26.3's high-level embfile_names/embfile_count read only the direct
EmbeddedFiles/Names array. Inspection of the installed pinned Python implementation
confirms that it does not traverse Kids. It can return zero for a nested directory.
That high-level API is therefore NOT a complete instrument for the registered tree.
The original probe records, PDFs, B implementation and protocol remain unchanged.

Use a new B_v2 implementation that traverses only the same catalog name-tree
metadata through MuPDF's low-level PDF dictionary/array/string APIs, with the
original depth/node/entry/type/duplicate/ASCII bounds. It uses an iterative stack
versus A's recursive traversal. No page or embedded-payload API, source role,
criterion, primary forecast, cap, filename normalization or source input changes.
The installed engine/version is unchanged. Both original and corrected instruments
are retained. Formal qualification must show complete nested-tree agreement and
preserve the high-level API's owned false-zero diagnostic as a preparation failure,
not as evidence about the actual PDF. No actual source parse has run.

Add valid nonroot Limits metadata to a separate v2 owned PDF constructor for
additional nested fixtures; keep earlier constructor/fixtures as recorded. This
does not diagnose the source PDF or claim the earlier nested fixture fully
conformed to every PDF name-tree requirement. Canonical fixture roles are explicit.
Raw string versus interpreted-key witnesses remain separate. No E1053 recovery,
scientific rerun, source/network/page/attachment body access or holdout admission.
