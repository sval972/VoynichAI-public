_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E780 — Query preparation stopped; no catalogue evaluation

## Plain-language explanation

We want a readable copy of the journal containing Rose's 1874 partial edition
of *Ars Notaria*. This would be a separate historical source, not an established
Voynich key or a replacement for the unread Mentz edition.

One public search-page open and one subsequently registered HTML download
identified Internet Archive's advanced-search form. The frozen preparation
test required explicit form-action and option-value attributes. The actual
form omitted them, so that test did not pass. No catalogue query, item metadata,
article PDF, historical rule text or new manuscript image was collected.

The result concerns our strict preparation definition. It does not show that
the search service fails, that the journal is absent, or that its usual browser
form cannot work. The next useful experiment is a separately registered test
of the source-informed public query request, with the uncertainty explicit.

## Protocol and results

Original registration `faa5d8f6f`; preparation freeze `b9c7b5002`; prospective
raw-form amendment v2 `80ee24280`; pre-GET form-code freeze `82491288c`.
The amendment retained the original protocol and checkers and permitted exactly
one preparation GET before any data request. The original zero-GET finalizers
were not run after this change; additive v2 records state the actual exposure.

Managed source `turn76view0` showed the official search page. Raw source
`literature/raw/E780/phaseA/entity.bin`: HTTP 200, complete retained entity,
242,014 bytes, SHA256
`9bc378919acf4d1fc516f655dc64370f489779d9083a214e7debc7ac97b099cb`.
Standard verified TLS, no redirect, retry, credentials, scripts or asset loads.
The retained-entity implementation does not claim universal strict wire validation.

The JSON query form is form index 4. Its literal opening tag has class/name/id
attributes and no `action` or `method` attribute. The frozen code defaults the
method to GET but requires an explicit same-path action. Its `fl[]` and `sort[]`
options omit `value` attributes; the frozen extractor reports no explicit option
values. Form names and JSON output controls exist. The gate nevertheless yields
**Phase A NOT_READY; Phase B NOT_EXECUTED**. No inferred default action, option
text conversion, revised field list or substitute query is admitted here.

Seven adversarial preparation-plan controls and thirteen source-free form
fixtures passed before the respective source accesses. Separate implementation
audit `results/E780/v1/form_source_audit_v2.json` passes 26 frozen byte bindings
and reproduces the negative form gate. Additive closure verifies the managed
mechanical checking using shared standard-library assumptions, not external
peer review, a proof of adequate definitions, API testing or historical truth.
All completed storage guards report zero Disk154/NTFS140 events. One oversized
local inventory display was truncated; it was not treated as a complete reading.

## Exposure and limitations

One managed preparation open; one ordinary documentation GET; **zero** actual
catalogue queries, item metadata GETs, PDFs or images. No native corpus text,
protected holdout, global dictionary or historical article body was opened.
Raw bytes, separate witnesses, frozen code/results and failed readiness are
preserved. The journal and its physical contents remain unverified. Structural
fit is not translation; no language, sounds, actual key, meaning or decipherment
has been established.
