# E1032 — Reported 200 did not authorize reading the body

Original report, source packet/headers, audit, seal and consumed aggregate remain
unchanged. This explanation adds no source view, retry or new experiment.

**Question.** Why is the directory result unknown after a reported 200 response?

**Approach.** Apply the preregistered header gate before reading any response
body, and distinguish transport metadata from archive contents.

**Findings.** The parsed client header representation had no Content-Type field.
The gate therefore refused body collection. Explicit application read calls,
observed body bytes and retained body bytes are all zero; the body artifact was
never created. No ZIP directory was parsed. Directory counts, expected-name
conditions and the primary proposition remain None, rather than zero or False.
The readers agree on the complete unavailable-state record, not on an archive
directory. The source attempt and its provenance receipts completed normally;
this is not an additional original P0 partial.

**Limitations.** Parsed client headers are not an authenticated origin-server
wire trace; proxy/server behavior is unobserved. Zero explicit application body
reads do not establish zero body bytes anywhere on the network. A reported 200
does not prove the resource is a ZIP, and the refusal does not prove that it or
the documented files are absent. No archive or member payload is available here.
No data/physical/native admission or language/key/meaning/translation follows.

**Next step.** Keep this exact bundle/source/context closed without retry,
weakened MIME gate, alternate endpoint/client/host/copy or body backfill. Preserve
the original absent body path and all source receipts. Seek a distinct independent
constraint before more model fitting or source acquisition.
