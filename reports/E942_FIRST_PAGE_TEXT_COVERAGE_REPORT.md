_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E942 — Retained PDF has matching first-page title and author literals

21 October 2026. CLOSED. P0 PASS_SCOPED_PROVENANCE;
P1 FIRST_PAGE_TEXT_LITERAL_COVERAGE_ONLY; prediction True.

## Plain-language explanation

**Question.** Does the institutional PDF hinted at in E941 contain the expected
competition title and four author names before its introduction?

**Approach.** Register one exact PDF request and a first-page text-only scope.
Two different extractors check the literal title and names in their own unchanged
text prefixes. Positive, negative, malformed and process-failure controls must
pass before source access. No page is rendered and no image or linked resource
is opened. This is a coverage check, not a test of what ground-truth labels mean.

**Finding.** One request retained 283,756 PDF bytes. Both extractors report five
pages, no encryption, and the expected title and all four names before the first
introduction heading. The abstract describes a handwriting-binarization contest
and its evaluation of submitted methods. The literal-coverage prediction passes.
Both raw text versions remain separate, including their different line endings.

**Contribution toward decipherment.** We now have a specific retained paper whose
first-page text matches the bibliographic lead. It can support a separately
registered methods question. The current result does not define reliable ink
labels, prove a training role, calibrate handwriting joins or read manuscript
words. H006/H012 remain untested; no language, key or meaning is established.

**Limits.** Text-layer coverage is not authenticated authorship, publisher edition,
DOI identity, historical provenance or rendered-ink/layout fidelity. Both programs
The whole encoded PDF/document structure and the whole first-page text were
Later page text, figures, images, masks, labels and result tables were not read.
Library internal font/image processing was not fully traced; no pixel operation
was requested. Prior E941 search already exposed abstract/introduction text;
E928's unselected record4 already exposed the DOI in lowercase. These are not
pristine or independent discoveries. Both source spellings and roles remain.

**Next step.** Register a separate bounded local methods reading on this exact
PDF SHA and proposed physical pages. Ask what the reference labels denote, how
they were created, what uncertainty is documented and whether any same-release
material has an explicit TRAIN role. Keep test illustrations/results/label values
closed to feature design. Missing definitions remain UNKNOWN. No automatic data
download, real joining measurement or native/script admission follows here.

## Exact source and exposure

URL https://users.iit.demokritos.gr/~bgat/ICFHR_2016_DIBCO.pdf.
Raw data/raw/external_methods/E942/entity.bin; SHA256 bc1324df12378fab4faf648891f117a2e2d92ffa9c08eefc199d8e4470f4f786; 283756 bytes.
One caller GET, exact resolved URL, eligible HTTP200/application/pdf/nocharset/
identity declarations, declaredlength=EOF=retained283756, stream and file hashes
agree. Parsed client headers are not all wire octets or a remote edition proof.
First actual command requested the registered require_escalated context; tool
execution0 and all terminal receipts retained. OS security token/networkwire
internals NOT_TRACED; no fallback, retry, redirect, alternate client or linked
source. Header/private values remain preserved without display. Source remains
local/hashbound under existing ignore/LFS rules, not a clone-availability promise.

Five physical PDF pages, unencrypted. pypdf extracts only physicalpage1;
PDFium extracts page1 after Poppler pdfinfo agrees on pagecount/encryption.
Prefixes stop at FIRST whole INTRODUCTION line under the frozen whitespace/
casefold rule. Each contains full expected title and all4 names; no punctuation,
diacritic, word or font repair. Prefixes 1175 and
1186 scalars; full page1 text versions
5312 and 5239.
All fulltext/prefix hashes and source versions in E942_exposure_log.json.
One combined 4220-scalar original ASCII projection,
COMPLETE_METADATA once. No fullfirstpage body, secondprojection or page view.
E941 7816/E938 1570 and older search tails stay CLOSED; E940/E939/E937 outcomes
and absences/empty directories unchanged, E919 different PDF not retried.

## Scientific correctness and preserved pre-source failures

29 owned text cases, 18 independent
header cases, 5 owned PDFs,
12 capture cases and
11 fresh full final paths passed in v4.
Owned positive, wrongtitle, missingheading, longprefix, encrypted and invalidPDF
cases; CRLF and all Python line-boundary cases; no punctuation repair; exact
prefix caps; status/MIME/charset/length/8MiBcap/headerless refusal/body clock and
receipt chronology. Six real failed/missing/deadline controls at BOTH PDF actor
positions and three request-partial controls, all reaped. Full output exclusive
write and strict JSON reread. No actual source in qualification.

v1 failed on missing pdftotext.exe in the installed bundle. A prospective
amendment BEFORE source replaced B text extraction with installed PDFium,
retaining Poppler metadata. v2 caught unsupported page/textpage context-manager
v3 caught read_text universal-newline conversion changing PDFium CRLF during
final verification; strict raw-byte UTF8 reread corrected it with original driver
archived. The v3 owned final remains ABSENT, never backfilled. All failed code,
logs, guards, outputs and new qualification subtrees remain. Predicate/fixtures
unchanged; no source-driven repair or original P0 partial. Existing installed
runtimes only, no package/environment download. Syntax warnings in inherited
header/builder spelling remain diagnostic artifacts, not hidden failures.

A uses pypdf plus regex/line prefix logic; B uses Poppler metadata/PDFium plus
manual line walk, with separate selectors and text versions. Shared JSON/SHA/OS/
controller and B pdfinfo child (5 owned processes) ended0/no deadline; PID
parents, commands, raw stdio, source before/after and final bindings checked.
Guarded actual run 7.085s. Registration
427cdec47, prospective amendment local commit852f4a6eb,
release5b2106c29; completed
permit before source. Freeze 426 artifacts/
16 selectedruntimefiles including PDFiumDLL, not full
environment/CAstore provenance. Exactly15ownedPDFpaths/105format-requiredxref
spaces were verified and explicitly excluded from text-whitespace lint after
freeze; all other staged text checked. PDF bytes/frozen hashes/LFS unchanged.
Final SHA256 665296e8406f9d0ff785f19217a9cd90c54fbf3d0977fdff42cb508b92a69dda.

## Preservation

242 closed scopes/17 original P0 partials/E901-E933 separate technical nonpasses.
No native body/pixel/feature/statistic/calibration/training/model/threshold/role
changes; no provider TEST/validation value admission. Native47TRAIN/28VAL/26FINAL,
public exclusions/E847 uncertainty/CATMuS reserved values remain. E936 prior
native pixel-view exposure explicit; E917 original final ABSENT/E933 lost return
UNKNOWN/actual stages ABSENT and every older frozen failure retained. All raw
versions/checksums/witnesses/uncertainty/protocols-results/splits-exposures/LFS/
490rowmap preserved. Fresh selected bindings rechecked; prior manifests linked,
not a full historical source replay. Scope64MiB including fixtures/raw/archives/
seal reserve; all artifacts/TEMP/cache/env project local/CPU only/no GPU/cloud/
ACTIVE to authorized about1% remaining/latest47%, with completion reserve.
Structural fit is not translation; no language/key/sound/meaning/decipherment.
