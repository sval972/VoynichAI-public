_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E896 — Bounded recent-publication metadata discovery

20 October 2026. Registered before implementation or network retrieval.

## Plain-language question and rationale

E895 passed a four-choice known-book image control, but its blank image also
received a unique winning label. This provides no unknown-plant identification
or semantic anchor for decipherment. Before choosing another mechanism, ask
whether a fixed recent-publication catalogue query supplies a distinct source
whose actual method could later be assessed. Metadata alone cannot establish
an executable cipher, inverse, translation, correctness or novelty.

## Fixed acquisition and prediction

Exactly one literal URL in data/metadata/E896_query_seed.json:
https://api.crossref.org/works?query.title=Voynich&filter=from-pub-date%3A2024-01-01%2Cuntil-pub-date%3A2026-10-20&sort=published&order=desc&rows=20&select=DOI%2Ctitle%2Cauthor%2Cissued%2Ctype%2CURL%2Clink

One public direct verified-TLS GET, no proxy, redirect, retry, login, contact,
linked article, abstract, full text, native example, installation or new model.
entity cap 2MiB, raw transfer and parsed-header representation preserved with
checksums. Parsed HTTP headers are not original wire octets. Reject non-200,
redirects, nonidentity content encoding, absent EOF, malformed or mismatched
Content-Length. Preserve incomplete/error artifacts; no client/query rescue.
Expected CPU <10s, wall <3min, new storage <8MiB; kill and wait owned children
on deadline, no resumed download. All files and caches in this project.

Prediction: at least one returned record has the literal word Voynich in its
title. This weak discovery prediction is not a method, novelty or semantic
test. Zero records or no direct title match is a valid negative. Technical
failure means NOT_READY. Source order and duplicate records remain separate.

Require strict UTF8 and JSON (duplicate object keys and NaN/Infinity refused),
root status ok, message-type work-list, message items list <=20, total-results
nonnegative exact integer, each item object. Validate requested metadata field
types and retain unknown/missing/oversized fields as explicit omissions. DOI
and title strings are source assertions, not certified identity. Original raw
bytes remain authoritative. No date inference or witness merging. Select no
article automatically: first assess returned DOIs/titles against closed scopes
with history lookup and manual review under a separate registered reading.

## Independent verification and human exposure

Producer and separate BUNDLED Python reference independently hash raw entity
and implement ordered metadata normalization. Shared OS/JSON/TLS and same HTTP
entity are explicit limits; not independent source witnesses. Compare all
records and SHA256. Source-free fixtures must cover good, zero, duplicate
records, missing/type/oversize/Unicode, duplicate JSON keys, nonfinite values,
wrong root/status/type, >20 records and byte cap; verify tampering is refused.
Tests and runtime/source bindings frozen and committed before launch permit.
Freeze and permit guards must complete before actual GET. No rerun or backfill.

One post-final ASCII JSON projection <=32000 scalars: ordered DOI/title,
first four author names, issued date, type, literal title-match flag, and
link MIME/domain summaries only. Titles <=384 scalars, DOI <=128, each name
<=128; oversized fields omitted with reason and raw preserved. No abstract,
article body, source images, native text or raw headers/errors displayed.
Exclusive reading intent and paired COMPLETE/PARTIAL/TRUNCATED return; an
incomplete/cap-stopped reading is not re-rendered or shortened. Technical and
scientific outcome separately recorded, with plain-language report and limits.

## Prior history and boundaries

Literal lookup returned UNKNOWN_IN_INDEX_COVERAGE (zero matches/candidates),
which cannot prove first use, independence or pristine data. Manual bounded
search of experiments/reports/preregistrations found E140's Otsu DOI metadata
and LR008's Naibbe DOI record; LR013 positional-entropy and LR014 dynamic-text
Crossref attempts are also explicitly known. Their completed reports were
read. Those article/method/access families remain closed: no retry by DOI or
alias, no claim this catalogue query repairs their unavailable full methods.
The new query is catalogue-level discovery, not another access route to those
papers. Any returned overlap must be labelled prior exposure, not new evidence.
Coverage is publisher-deposited Crossref metadata, not all recent research.
No abstract requests; date and title filtering is the remote catalogue's claim.

Preserve sources/checksums/separate witnesses/frozen protocols, failures,
split/exposure logs/LFS and historical commit map. 47 TRAIN/28 validation/26
FINAL physical groups remain protected under existing exposure exclusions;
E847 public-example reconciliation remains unresolved. No native feature
design/statistics/calibration/training or holdout opening. No language, key,
cipher family or decipherment. 195 closed scopes/15 original P0 partials at
registration. Goal ACTIVE, latest 6% remaining, user stop around1%; no reset,
push, publication, researcher contact or Azure provisioning.
