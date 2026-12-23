# E946 — Proposed Trithemius/Polygraphia library-record pointer

21 October 2026. Register before implementation or source query.

## Question, evidence and prediction

H002 needs a complete constrained encoder and inverse, with source-bound examples
and ambiguity policy. E945 closes the current 2016 ink-control readiness branch;
E552 already tests seeded connection costs, so another such toy is not progress.
E930's decision favors an independent historical mechanism source. Fontana and
Willis lack a complete admitted key/recipe; their closed scopes remain closed.
Trithemius and Polygraphia are proposed lookup keys, not verified author/title/
date/edition/rules. No period match or manuscript ancestry is assumed.

ONE web.run call, exact arguments:

    search_query=[{q:'"Trithemius" "Polygraphia"',domains:['e-rara.ch']}]
    response_length='short'

Primary prediction: at least one qualified literal record URL in the first 8000
Unicode scalars. This tests pointer presence only; no identity or mechanism claim.
No followup open/find/click/GET/PDF/image/OCR, second query, spelling/domain/copy/
edition fallback, dataset/native/holdout/model access. Stop at the pointer result.
Source-history root lookup has UNKNOWN_IN_INDEX_COVERAGE; manual Markdown review
and known old raw filename candidates recorded. Misses do not establish first use,
pristine material or independence. Old raw tails are not reopened for novelty.

## Fixed representation and grammar

Adopt E931 wrapper/window/driver/reading machinery, separately versioned E946.
Exact index0 integer, exact call, bool exception flag, ordered UTC start/finish;
serialized return cap2MiB. STRING unchanged, otherwise ordered text blocks joined
LF, otherwise sorted compact JSON. First8000 Unicode scalars; full/window/tail
lengths and UTF8 hashes saved. Tail CLOSED; managed wrapper is not an HTTP entity,
authenticated provider or independent historical witness. Backend/wire unknown.

Qualified URI: exact lowercase `https://www.e-rara.ch/`, optionally ONE collection
segment1..32 ASCII lowercase letters/digits/underscore/hyphen plus slash, then
`content/titleinfo/`, then1..12 ASCII digits, optionally one trailing slash.
Synthetic locator syntax, not validity/work/edition proof. No bare host, HTTP,
port, credential, uppercase host, query, fragment, decoding/normalization, percent,
other route, punctuation trimming or unsupported suffix salvage. Preceding ASCII
alphanumeric or `_:/@?&#=.-` rejects. Following Unicode whitespace or quote,
apostrophe, parentheses, square/curly/angle brackets, backtick, comma or true full
return EOF required. Window cutoff with nonempty tail is ineligible. Preserve
literal spans/source order/duplicates; max20 occurrences/5 unique else refusal.
Select FIRST unique only, without judging title/date/plausibility.

P0 provenance separate from P1 CANDIDATE_LITERAL_URL_ONLY/NO_CANDIDATE_IN_REGISTERED_
WINDOW/SOURCE_TOOL_EXCEPTION/NOT_READY_CONTRACT. Normal no match False; exception/
refusal None. No work-absence or failure-cause inference. Missing/failed/deadline
required original actor is P0PARTIAL, never rerun/backfill. Complete disagreement
technical nonpass. One combined original ASCII projection, COMPLETE/PARTIAL/
TRUNCATED return logged once; no shorter rerender or tail extension.

## Scientific checks and preservation

Separate regex and manual scanners/window derivations; reference imports no
producer. Qualify route/collection/ID bounds, punctuation, source order, duplicate,
Unicode, window cutoff, type/time/error/caps against explicit expected outcomes.
Four fresh whole-driver final write/strict reread cases: positive, negative,
refusal, exception; six real failure/missing/deadline controls covering BOTH
positions, all killed/waited. Standalone success/strict-JSON controls required.
CPU seconds-to1minute, <=32MiB scoped artifacts, worker20s limits. Existing local
runtimes only; project-local artifacts/cache/TEMP/env. No install/GPU/cloud.

Freeze code/query/capture/qualified fixtures/runtime fingerprints, local release
commit and terminal permit before exclusive one-call intent. Preserve failed
editions and never adjust criteria after source. Original raw/hash/witnesses/
uncertainty/frozenresults/splits/exposurelogs/holdouts/LFS/commit map unchanged.
New plain-language report explains question, findings, limitations and next step.
Commit useful work locally, update concise state/session at milestone. No push,
publish/contact/provision/reset. Goal ACTIVE to about1% allowance with reserve.
Structural fit is not translation; no language/key/sound/meaning established.
