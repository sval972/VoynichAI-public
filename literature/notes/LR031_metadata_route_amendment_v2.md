_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# LR031 metadata-route amendment v2, before further requests

the512KiB read cap and stopped that response before JSON decoding/retention. Its
receipt recorded only AssertionError, losing diagnostic context and the received
prefix. Do not invent a checksum, complete source or identity for those discarded
bytes. That API can include file patches, so its body is unsuitable for the
metadata-only boundary. No body from that response was shown to the researcher,
used for features or parsed. This is an access/retention failure, not a disk fault.

The second, quoted-snapshot response was retained. Read only commit identity and
file names/patch-presence metadata, not patch bodies. Preserve its original bytes.
Do not claim absence of native content until metadata classification is checked.

Use the dedicated git/ref and git/commits endpoints, which give identities and
trees without file diffs, then a filename-only recursive git/tree. Freeze this
route change before requests. Increase metadata request attempts from3 to5 in
total (two original plus three dedicated git requests); leave the24-request,
12-code/doc-file and4MiB combined limits unchanged. Retain any cap+1-byte prefix
as explicitly partial quarantine metadata, never an acquired complete source.
No body from unclassified patch-bearing response enters native features/reports.

All original failures and scope versions stay. This is an access-route amendment,
not scientific postoutcome tuning or loosening native exposure rules. Current
E344controls already frozen and unaffected. Static code review only; no pipeline,
corpus, image, installation, contact, publication, Azure or reset.
