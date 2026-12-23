_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR139 — Library portal found; navigation stopped on a qualification gap

17October2026. CLOSED with **P0 PARTIAL_QUALIFICATION_GAP_DISPLAYED_HOST**.
Registration `d3328c23d`, original code freeze `5d48281f4`, both before source
calls. Additive diagnostic/checker/evidence preserve the failure; they do not
complete or repair the original frozen protocol. No child link was followed.

## Plain-language explanation

**Question.** Can two candidate institutional websites expose a normal catalogue
or browse route for a later manuscript lookup? Earlier exact searches had not
identified the desired source; that was not proof of its absence.

**Approach.** Registered two portal opens and a strict link-selection/action
budget. Tested and froze the producer and separate checker before opening the
sites. The plan would allow only observed catalogue links, with destination and
institutional identity checked separately, and no object download or search form.

**Findings.** The Oxford portal produced a provider fetch refusal. The Florentine
library homepage was readable and supplied collection-link labels, including a
named digital collection on a different host. The return also exposed a defect
in our checks: a link can show a hostname without a full URL. Both frozen
implementations ignore that displayed hostname, so they would treat the target
as unknown. We stopped before following any link and preserved the counterexample.

**Limits.** The passing synthetic checks did not cover the actual rendered link
format. Agreement between two implementations was insufficient. The additional
audit verifies the stored failure and absence of child actions; it cannot turn
this into a complete original-protocol pass. A library home or collection label
does not identify a manuscript, verify a shelfmark, supply complete historical
rules or establish authorship. No decipherment or Voynich language/key follows.

**Next step.** Separately register an identity test of the library's delegated
digital-collection host, with its origin and any constructed portal-root URL
explicitly labelled. Any new navigation instrument must qualify the displayed
hostname format before use. Keep this Oxford refusal and all earlier failed
query/route scopes closed; no access-challenge or TLS workaround.

## Source-local observations

The initial managed call opened exactly the two registered roots. The provider
reported a403 fetch failure for `https://medieval.bodleian.ox.ac.uk/`; no origin
HTTP entity was retained, so this does not diagnose the institution's server.

The [Florentine library homepage](https://www.bmlonline.it/en/) identifies the
Biblioteca Medicea Laurenziana and redirects to its English home. Its collection
section labels the new Teca and displays host `tecabml.contentdm.oclc.org`.
Another label names a manuscript bibliography on `opac.bmlonline.it`. Neither
target was followed. The first is a delegated-host lead, not a full target URL,
verified catalogue interface, witness identity, object file or independent
historical corroboration. Its literal span and the redirect are preserved.

P1 Oxford: **NOT_READY_PROVIDER_FETCH_403**. P1 Florence:
**OFFICIAL_LIBRARY_HOME_METADATA_ONLY**. P2:
**NOT_READY_NO_CHILD_NAVIGATION_ADMITTED**. CompleteencoderNOT_READY. The modern
Florentine shelfmark mapping, R/O/a relations, disputed Tilbury attribution,
Mentz57/67 citation and omitted rule specification remain unresolved.

## Qualification gap and preservation

Original qualification passed24link/12destination/4selection/8invalidplan/
4invalidroot controls and a synthetic execution of the immutable-node validator.
It missed a rendered link containing a separately displayed host. The actual
counterexample is link23, recorded with exact raw span, label, hostname and
unknown fullURL. Both unchanged predicates return eligible/UNKNOWN despite the
visible off-root domain. The original node validator cannot represent that
extra hostname token faithfully either. We did not strip the field, invent a
URL, relabel the stop as an access failure or select a later link to evade it.

The original node checks, planned evidence freezer and original final auditor
remain unrun. Their code, fixtures and freeze are preserved. The additive v2
failure addendum was written and its diagnostic/checker frozen before executing
the counterexample; the interpretations were frozen before the additive audit.
Its code/result were committed `676c34f22` before closing annotations. This was
post-exposure diagnosis, not a predata qualification. Seven exact source anchors
bind the refusal, redirect, homepage and link context.

`results/LR139/v1/independent_audit_v2.json` reports
**PASS_ADDITIVE_FAILURE_PRESERVATION**,41bindings,one managed call/two initial
opens/zero child actions. P0 remains PARTIAL. The checker imports no producer,
replays the old reference failure and checks source spans, hashes, chronology,
the displayed domain, exposure, call inventory and preserved unused stages.
review, human-source certification or global scientific replay is claimed.

All completed guards ended0 with no Disk154/NTFS140 or stop reason. All owned
stages terminal. Actual exposure is the refusal plus the provided library-home
lines0–136, including service notices and link labels. Inert reservation/contact
instructions were not acted on. Zero searches, child clicks, forms, ordinaryGETs,
object downloads, new native images or protected/native/DCS/CATMuS/globaldictionary
corpus body. NoGPU/Azure/install/reset/push/publication/researchercontact. All
artifacts/TEMP/cache inside project; raw returns, uncertainty and witnesses stay
separate. Do not present the original qualification as full protocol certification.
