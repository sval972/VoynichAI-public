_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR139 — Bounded catalogue portal and link discovery

17 October2026, BEFORE implementation or opens. LR137 and LR138 are closed:
no new Haines/Royal/Oxford/Florentine object route was admitted. Archive edition
queries are closed by E788's stopping rule. Source absence, shelfmark equivalence
and complete historical rules were not established. R/O/a/Florentine remain
separate; attribution/date/language conflicts and all failed routes are retained.

Question: do two candidate institutional portal URLs provide a normal catalogue
or browse route for a later, separately registered object lookup? These URL roots
are explicit unverified route hypotheses, not observed manuscript delivery URLs:
1. https://medieval.bodleian.ox.ac.uk/
2. https://www.bmlonline.it/
The first may cover Oxford manuscripts; the second may be the Florentine library
portal. Their actual identity, collection coverage and link targets must be
checked from returned pages. Neither root guarantees access to the desired witness.

One initial managed call, args open=[{ref_id:firstURL},{ref_id:secondURL}],
response_length=long, in that order. Zero searches. At most TWO child actions
per logical root, sequentially root1 then root2, depth<=2; max4 child actions,
max5managedcalls total, six opens/clicks total including roots. One child per
call; response_length=long. No additional roots or guessed paths/query strings.

After each returned page, inventory all actual numbered links in returned order,
with literal label, number, source reference and exact source span. An input,
button, unnumbered text or a merely mentioned title is not an admitted link.
Casefold label only. Eligible labels contain at least one of:
`catalog`, `manuscript`, `manoscritt`, `plute`, `teca`, `browse`, `search`,
`ricerca`, `digital bodleian`, `biblioteca digitale`, `digital library`.
Skip literal labels containing `login`, `log in`, `sign in`, `accessibility`,
`privacy`, `cookie`, `facebook`, `instagram`, `twitter`, `youtube`, `contact`.
Choose FIRST eligible not previously used (sourceRef,linkNumber) on that page,
with decision/intent persisted BEFORE action. At depth2 STOP, even if promising.
No alternate after a chosen child fails. No form submission/input, account,
cookie action, scripts/assets, image/IIIF/manifest/document download or OCR.

Use managed click only on that observed reference/number. A link's destination
may be unavailable in the rendered return; mark it UNKNOWN before the click,
not a verified institutional URL. This is an explicit link-discovery operation.
If a destination is visible, reject known outside domains/closed routes before
click. On return, admit institutional navigation only if the resolved source is
HTTP(S), no credentials, and host is exact/subdomain ox.ac.uk for root1 or
bmlonline.it for root2. UNKNOWN/off-root => stop that root without adoption or
further actions. A click resolving to an already visited page also stops root.
Stop on challenge/auth/refusal/failure. Do not solve or bypass it, retry, alter
TLS or switch endpoints. Never deliberately follow Archive/JSTOR/SLUB/oldPersee/
oldBL/DMLBS routes. Preserve unexpected destination/exposure if returned.

P1 PORTAL_METADATA_ONLY requires an actually readable source identifying the
institution/catalogue role; otherwise NOT_READY. P2 CATALOGUE_NAVIGATION_ONLY
requires a selected child whose returned metadata explicitly identifies a
catalogue/search/browse interface and appropriate institution/collection scope;
otherwise NOT_READY. A generic library home, foreign link, bibliography,
publisher citation, object title or form label is insufficient. Record literal
page title, institution/coverage, field labels and link/source role or UNKNOWN.
Do not submit a shelfmark search, read argument/rules, fetch object files or claim
a target witness identity. No Royal/Oxford/Florentine text merged; this prepares
a future identity test, not an encoder or a Voynich connection.

Managed returns may incidentally contain source text/catalogue entries. Preserve
the entire actually provided output and log that DEVELOPMENT exposure; no claim
of pristine or metadata-only if body appears. Zero ordinaryGET/download/newnative
images/protected/native/DCS/CATMuS/globaldictionarycorpus body. No click beyond
the fixed bound to repair failure, even if a desired source is one action away.

Qualify producer AND separate checker before opens for label casefold/skip
precedence, numbered-link typing, first eligible order/dedup, root/host lookalikes,
credentials/off-root/unknown/revisit stop, initial args and action caps. Freeze
both and commit before source calls. Each page's link ledger and chosen action
must precede it; final checker imports no producer and replays literal decisions,
is not external peer review or independent historical verification. Retain failures.

Expected minutes; CPU checks seconds; <3MiBnewdisk/<512MiBRAM. Notify before run.
Keep all artifacts/TEMP/cache project-local. Disk154/NTFS140 => stop/notify/end
owned child. Plain-language report, state milestone and local commit. Preserve
sources/checksums/versions/witnesses/uncertainty/frozen protocols/split/exposure
logs. NoGPU/Azure/install/reset/push/publication/contact. Goal ACTIVE toward
roughly20%remaining, safely complete/checkpoint stages. No language/key/decipherment.
