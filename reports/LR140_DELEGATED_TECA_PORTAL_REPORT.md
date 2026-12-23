_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR140 — Delegated host returned an unidentified JavaScript shell

17 October2026. CLOSED. Registration `d483d87f9`; code and separate checker
freeze `0d38deb40`, before source. P0 scoped provenance PASS. P1 collection
metadata and P2 catalogue navigation NOT_READY; witness identity UNVERIFIED.

## Plain-language explanation

**Question.** Does the digital-collection host named by the Florentine library
identify its collection and provide a normal catalogue route? The hostname was
observed on the library site, but the HTTPS root was an explicitly registered
URL hypothesis, not an observed manuscript-delivery link.

**Approach.** Corrected the link-decoding instrument in a new frozen experiment,
preserving LR139's original failure. Both new implementations were checked
against the actual, already exposed link format before this source call. The
protocol allowed one portal open and at most two checked child clicks; a generic
application shell could not authorize any child.

**Finding.** The [portal](https://tecabml.contentdm.oclc.org/) returned generic
CONTENTdm branding and a three-line JavaScript-required message. It supplied no
BML/Plutei collection identity or numbered catalogue links. We stopped after
the initial open, with no child click, script execution or object acquisition.

**Limits.** This result does not establish that the collection is absent or
inaccessible in an ordinary browser. It establishes only that this bounded
managed return did not identify it. No manuscript, modern shelfmark equivalence,
historical rule, authorship, language/key or decipherment was tested.

**Next step.** A separately registered check of OCLC's official public metadata
API documentation could establish whether an ordinary documented catalogue
route exists. Do not guess or query endpoints from memory, load hidden scripts,
repair this shell with further clicks, bypass an access challenge or promote
the delegated-host label to object identity. The full historical encoder remains
unready, and the fuller Mentz edition is still unread.

## Correctness and scope

Pre-source qualification passed12parser fixtures, including the retained LR139
return with all46numbered links;32target-host/asset/conflict cases;19link cases;
4first-selection,8context-stop,4return-state,5invalidcontext and6invalidplan
controls. It executed the actual node checker on a synthetic source. The actual
LR139 return is an exposed DEVELOPMENT regression, not a pristine holdout. The
new decoder preserves labels and displayed hosts separately and retains malformed
numbered formats as unsupported/ineligible; no old code or result was replaced.

The actual return has no numeric links. Its immutable node records an allowed
resolved host but metadata_ready=false and stop reason UNIDENTIFIED_JAVASCRIPT_
SHELL. These are separate gates: correct hosting is not collection identity.
The checked node permits no action. Manual interpretation/exposure was frozen
before the final audit. Prepared depth1/2 wrappers were unused.

`results/LR140/v1/independent_audit.json` reports
**PASS_SCOPED_DELEGATED_PORTAL_RECORDS/P0 PASS_SCOPED_PROVENANCE**:
33bindings,one managed call,zerochildren,one node,fourliteral anchors. It imports
no producer and replays parser/host/choice/stop fixtures, actual empty-link
inventory, source spans, arguments, timestamps, hashes, bounds and exposure.
human-source certification, historical truth or semantic completeness proof.

All completed guards ended0 without Disk154/NTFS140 or stop reason. The actual
shell session was polled to terminal before dependent work. All owned stages
terminal. Zero searches/forms/ordinaryGETs/downloads/images/OCR/API queries,
JavaScript/assets execution or browser profile creation. Actual exposure is
only the generic shell; no historical, native, protected, DCS, CATMuS or global-
dictionary corpus body. NoGPU/Azure/install/reset/push/publication/contact.
All artifacts/TEMP/cache remain project-local; raw returns, uncertainty, separate
witnesses, frozen failures and split/exposure logs are preserved. LR139 remains
PARTIAL; LR140's successful scoped checks do not repair it.
