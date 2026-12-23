_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR138 — Test a Florentine manuscript locator without assuming its modern mapping

17 October 2026, before implementation or searches. E786's frozen observation
of Rose printed304 reports `cod. Laurent. XXX 29 (membr. saec. XIII)` and heading
`Incipit ars notaria aristotilis`. These are editorial claims about a separate
Florentine witness. Its actual manuscript, modern shelfmark, heading, date and
digital availability have not been inspected. The heading does not establish
Aristotle's authorship. R/O/a remain separate; Arundel is reported dependent on
Oxford. No complete historical encoder or Voynich language/key is established.

LR137 supplied no new Haines/Royal/Oxford delivery pointer; the bibliography
false lead is closed without repairing its frozen word filter. E788 closed the
Archive edition-query family. SLUB/JSTOR/TLS/challenge failures stay closed.

Question: can institutional metadata identify the reported Florentine witness
and a literal future delivery pointer? The proposed modern spelling `Plut.30.29`
is an explicit locator hypothesis, not a verified conversion of Rose's `XXX29`.
The candidate institutional roots bmlonline.it and unifi.it must have their
actual source role checked in the returned metadata; a domain alone does not
prove holding ownership, manuscript identity or independent witness evidence.

One managed call, response_length long, three exact queries in this order:
1. q=`"Laurenziana" "XXX" "29" "notaria"`, domains=[bmlonline.it,unifi.it].
2. q=`"Plut.30.29"`, domains=[bmlonline.it].
3. q=`"ars notaria aristotilis" "Laurent"`, domains=[bmlonline.it,unifi.it].
No fourth query, changed spacing, alternate title, locator repair or paging.

Candidates require nonempty scalar title/excerpt/URL and a complete retained
source span. HTTP(S), no credentials, exact root/subdomain only. Casefold only;
no OCR or Unicode normalization. TITLE must contain at least one exact locator
string: `xxx 29`, `xxx.29`, `30.29`, `30. 29`, `30,29`, or `30, 29`. Combined
title/excerpt must contain `notaria` or `notoria`. The title-locator requirement
is fixed before data to reduce LR137's bibliography co-occurrence failure; it
does not certify that every accepted lead is a manuscript record. A source
merely citing Rose's work is not an identified original witness.

Record all returned candidates and dispositions before opening. Open only the
FIRST eligible candidate per root in overall returned order, max2 opens, one
per call/response_length long. Preserve separate sources and exact source roles.
No replacement after failure. Max3 managed calls total (one search +2 records),
zero clicks/finds/ordinaryGETs/downloads/PDF pixels/render/OCR/explicit extraction.
No Haines/Royal/Oxford/Archive source request or prior failed-route retry. Stop
the route on challenge/auth/failure, without interaction or fallback.

Read only source identity/catalogue metadata and links. Record literally given
institution/collection/shelfmark/work heading/folios/material/date/language/
source copy/digitization status. Keep absent or conflicting values UNKNOWN.
P1 WITNESS_METADATA_ONLY requires actual catalogue metadata linking the locator
to the treatise heading/title, and explicit holding/collection role; otherwise
NOT_READY. A modern shelfmark alone does not verify the mapping from Rose's
older locator, date, text completeness or authorship. Record that mapping as
UNVERIFIED unless the source explicitly supplies the equivalence/old citation.
P2 FIRST_LITERAL_DELIVERY_POINTER_ONLY if a label+URL/managedlinkID explicitly
for that object is present; otherwise NOT_READY. Record the first such pointer,
DO NOT FOLLOW it. Bibliographic links or generic collection viewers do not
establish object delivery. No guessed URL from an identifier.

Managed returns may incidentally include body text. Retain/log the entire actual
provided DEVELOPMENT exposure; do not claim pristine or metadata-only if body
appears. No new operative rule, full encoder, author, language/key or Voynich
connection adopted. No source absence inferred from zero or incomplete results.

Before searches, qualify producer AND a separate independent checker for title
versus excerpt locator, exact variants, bibliography false leads, missing fields,
lookalike hosts/credentials, first per root and call bounds. Freeze both and
commit before source calls. Final audit imports no producer; reconstructs raw
are not external peer review or independent human manuscript reading.

Expected minutes, local CPU checks seconds, <2MiB new disk/<512MiB RAM. Notify
before execution. All artifacts, caches and TEMP inside project. Stop and notify
on Disk154/NTFS140; end owned child before continuation. Preserve raw sources,
checksums, separate witnesses, uncertainty, frozen failures and split/exposure
logs. Plain-language report, project state milestone and useful local commit.
No native/DCS/CATMuS/protected/globaldictionary corpus body, newnativeimages,
GPU/Azure/install/reset/push/publication/contact. Goal remains ACTIVE toward
roughly20% allowance remaining, safely complete or checkpoint stages first.
