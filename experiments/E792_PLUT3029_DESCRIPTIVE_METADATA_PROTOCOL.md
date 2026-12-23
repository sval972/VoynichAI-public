_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E792 — Descriptive metadata for the literal Plut.30.29 lead

17 October 2026, before implementation or GET. E791 returned the same modern
catalogue record twice: `/plutei`, pointer integer 607275, title `Hugonis
Satiliensis geomantia et alia aliorum opera`, shelfmark `Plut.30.29`. No historical
identity is established. Both copies remain separate; choose the first qualified
record in first-query raw order, never an aggregate or guessed object number.

Question: does the one literal record provide readable descriptive metadata and
an explicit catalogue reference to the shorthand work? Rose's old-to-modern
mapping, authorship, dating, witnesses and rule completeness remain unresolved.

Source gate: independently reconstruct E791 query schema/qualified shelfmark
lead from raw first response. Collection must literally `plutei` or `/plutei`;
safe API token remains E789 source secondary_alias `plutei`, no slash stripping.
Pointer nonnegative integer(notbool) or 1..10 ASCIIdecimal string, retained as
source type/spelling. Use its literal decimal representation for URI, no sibling
ID inference from find `607276.cpd`, no record guessing/fallback. Current source
fixes pointer607275. Bind source rows and LR142 literal dmGetItemInfo signature.

Exactly one unauthenticated GET:
`https://tecabml.contentdm.oclc.org/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/plutei/607275/json`.
No redirect/retry/auth/cookies/proxy/range/TLS change/alternate method. Provider
describes this as descriptive and administrative metadata and notes server-side
OCR-presence/file-size calls; no client OCR/full-text/body/image request. Unknown
fields retained, never treated as scripts/links/instructions. No source link or
filesystem-looking string followed. Hidden/admin/config values are not permission.

Reuse E790 frozen complete HTTP/strict UTF8 JSON/stop controls and immutable
retention/process components by hash. P1 complete JSON or NOT_READY. P2 requires
top-level object with no error/errcode or false success flag, nonempty scalar
title/subjec; preserve empty arrays/objects and unknown fields without coercion.
P3 EXACT_LOCATOR_METADATA_ONLY only if subjec.casefold equals one of the two
fixed shelfmarks; otherwise NOT_READY. Optional dmrecord is recorded verbatim;
its equality to the requested pointer is a separate typed observation, not
assumed from provider examples or repaired if discrepant. No title equivalence
or witness identity is inferred from metadata fit.

Create a bounded scalar-field index of title/subjec/descri/relati/source/creato/
contri/date/datazi/rights/dmrecord/find: missing/type/character and UTF8 length,
raw JSON pointer, casefold literal phrase occurrences `ars notaria`, `ars
notoria` in title/descri/source only. Preserve full raw values in source; no OCR,
punctuation/space normalization or completion of truncated fields. Phrase hits
are catalogue wording only, not proof of content, authorship or rule sufficiency.
Manual field reading follows terminal independent audit and logs exactly which
source values were exposed. No manuscript-text evaluation or native holdout.

Max1GET/2MiB entity/<8MiB new disk/<256MiB RAM/local CPU/socket45/child120/
parent180sec. Access/HTML/transferfailure ends stage, no alternative or repair.
Notify before run; wait same shell session terminal before audit. Disk154/NTFS140
stop/notify and end/wait owned child; project-local artifacts/TEMP/cache only.

Qualify source-token/pointer selection and no find fallback, exactURI, metadata
schema/typed equality/phrase discrimination, invalid/deep/duplicate JSON and
scheduling/path/stop controls before source. Reuse old unchanged HTTP/retention/
process fixtures by hash. Freeze producer and separate checker/commit before
GET. Independently reconstruct raw selection, URL, typed findings, checksums,
not external review. Preserve partial failures and original reports.

Report in plain language/state/local commit. Catalogue DEVELOPMENT only: no
item body/OCR/vocabulary/image/IIIF/manifest/browser/scripts/native/protected/DCS/
CATMuS/global dictionary bodies; no holdout opening. Any later page-structure or
image stage needs separate preregistration, access/readiness and resource bounds.
No GPU/Azure/install/reset/push/publication/contact. Preserve witnesses and
uncertainty. Full encoder NOT_READY; no actual key/language/translation or
decipherment. Goal ACTIVE until roughly20% account allowance remaining, with
active experiments completed or safely checkpointed.
