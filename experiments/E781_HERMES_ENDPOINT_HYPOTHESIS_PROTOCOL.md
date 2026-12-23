_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E781 — Direct public catalogue endpoint hypothesis and separate item metadata

17 October 2026. Prospective registration before any E781 request or actual
catalogue data. E780 is closed NOT_READY and is not reopened. Its public raw
query form supplies q/fl[]/sort[]/rows/page/output names and JSON output but
omits the explicit action and option values required by that frozen gate.

## Question and predictions

Can a source-informed, explicitly unverified GET construction return a usable
Hermes 1874 catalogue result and independent journal-container metadata? This
tests actual endpoint behavior; it does not claim E780's documentation gate
passed, infer a browser's default submission, or change a native fit criterion.
P1 predicts valid bounded JSON catalogue data; zero hits is permitted and is
not archive-wide absence. P2 predicts at least one explicit journal/year/volume
metadata lead; failure is retained. No original article body or sign rule is
admitted by metadata alone. Rose 1874, unread Mentz 1912, and disputed Tilbury
attribution remain separate. Hermes publication metadata comes from LR133.

## Fixed request and selection

One GET to the source-observed https://archive.org/advancedsearch.php with exact
q `title:hermes AND year:1874 AND mediatype:texts`, repeated `fl[]` values in
order identifier,title,date,year,volume,creator,mediatype; `sort[]=identifier asc`,
rows=50, page=1, output=json. Percent-encode using UTF-8 form encoding; no callback,
cookie, login, form submission, scripts, redirects, retry, alternative host or
second query. Server support for this construction and the requested volume
field is explicitly a hypothesis, not a documented fact. Save the exact URL,
ordered parameters, echoed server parameters if any, all response bytes and
uncertainty. No missing fields supplied from identifiers.

Catalogue admission requires exact requested URL, HTTP200, complete retained
identity-encoded application/json or text/json, strict UTF8, no duplicate keys or
nonfinite numbers, object responseHeader with exact integer status=0, response
object with integer numFound>=0/start=0 and docs list length<=50<=logical bounds
(numFound>=len(docs)). Reject explicit error/errcode/nontrue success. Preserve all
returned records/dispositions in order, including malformed candidates. A safe
identifier is scalar ASCII [A-Za-z0-9._-]{1,100}. A title must be scalar or a list
of strings containing whole-word Hermes. First up to THREE distinct qualifying
IDs in returned order only. No selection by content, cleaner scan or filename.
Ambiguous/bad identifiers, nonstring title members and duplicate IDs are logged
and skipped; no repaired ID, pagination or replacement candidate after failures.

One GET per selected ID from the LR135-documented
https://archive.org/metadata/{identifier}; maximum three. Each remains a separate
copy record. Complete exactURL200/JSON gate as above, object metadata with exact
scalar identifier, files list of objects; [], error/errcode/successfalse/wrongID/
wrongtype are NOT_READY. Preserve full metadata, raw fields and all files; report
PDF-like entries with literal filename/format/source/size/md5/sha1/private fields.
No filename synthesized, no file payload/preview/OCR/fulltext/image downloaded.

P2 is CONTAINER_METADATA_ONLY only if title explicitly whole-word Hermes, year
or leading publication date explicitly 1874 with no conflicting recognized
year, and volume explicitly 8 or Roman VIII with no conflicting volume. Missing
or ambiguous fields are UNKNOWN/NOT_READY; title alone cannot establish a
journal, so require a title containing a journal-description term (Zeitschrift,
Journal, Philologie) OR description explicitly mentioning journal/Zeitschrift.
Record criterion failure and raw values. This does not establish physical issue
completeness, Rose article presence, access rights, attribution or historical truth.

## Correctness, acquisition and stop bounds

Qualify producer AND separately implemented checker on source-free fixtures for
URL order/encoding, HTTP/JSON gates, duplicate keys/nonfinite/bool integers,
first-three order/dedup/unsafeID/listtitle, unknown/conflicting year/volume,
metadata error/wrongID/private filename preservation, caps and exclusive paths.
Freeze both and fixtures, commit BEFORE first actual query. No producer imports

Reuse unchanged retained-entity code and its OP005 qualification; strict wire
validation is not claimed. Four GETs max, 4MiB each/16MiB raw total; no retries,
redirects/ranges/auth/cookie sending/TLS changes/OS changes. Keep error graphs and
unclassified fragments separate from entity bytes. Each child socket45sec,
child on timeout. Stop future requests on rate/auth/shared challenge (403/401/
429 or non-JSON HTML challenge); never bypass. Failed individual JSON metadata
can be retained and later preselected independent items still tried. No new
choices/replacements. Storage Disk154/NTFS140 => stop/notify/end owned child.

Notify before run: <=6min CPU/network, <=16MiB raw/<24MiB total/<512MiB RAM.
All artifacts/TEMP/cache/logs inside project. No GPU/Azure/install/reset/push/
publication/contact. Preserve raw editions/checksums/uncertainty/exposure logs/
prior failures. No native/protected text/image/global dictionary; historical
metadata only is DEVELOPMENT, not pristine evaluation. Report plain-language
question/approach/results/limits/next; update state and commit at milestone.
No language, sounds, intended key, meaning, translation or decipherment claim.
