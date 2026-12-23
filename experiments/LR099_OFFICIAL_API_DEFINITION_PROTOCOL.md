# LR099 — One official public API-definition metadata dependency

Prospective16October2026, while LR098PhaseBconditional bodyrequest remains
UNUSED. LR098's6managedretrieval cap is reached; no new managed request there.
Distinct dependency: directacquisition of the official APIdefinition after
managedtool reports it inaccessible, without an HTTPstatus proving serverdenial.
No blocked PMCbrowser/EuropePMC403page retry or authenticationbypass.

ExactlyONE GET to
https://www.ebi.ac.uk/europepmc/webservices/rest/application.wadl
using OP005qualified reader, chunk65536/cap4MiB/timeout60s. No alternativeURL,
queryparameter, retry, image/articlebody or linkedXSD/DTDrequest. Normalredirect
finalURL recorded. Preserve status/headers/rawbody/EOF/errorgraph/checksum.
File is a public machine-readable service-definition candidate; existence and
availability UNKNOWN beforeGET. Failure is retained, no sourceavailability
claim beyond actualoutcome.

Admit definition only HTTP200/clientEOF/declaredlengthmatch(ifpresent), valid
XML with WADLapplication root. RejectDOCTYPE/ENTITY declarations beforeparse;
do not load externalresources. Extractall resources bases and resource/method/
doc paths, preservingrawXML. If it explicitly declares a fullTextXML resource,
record exactbase/path and URItemplate; do not manufacture an endpoint from
memory or fetch article withinLR099. If declarationabsent, routeNOTREADY.

No new generic numericalcode: standardXML parse plus exactnode/path ledger;
pre-GET >=8sourcefree fixtures for namespace/root/path/rawtext/ambiguity/no
externalentity validation. Freeze code beforeGET/output before independent
parseraudit/auditcode separately. Independent parser reconstructsallresource
bases/paths/methods from rawdefinition, exactmatch; no network duringaudit.
No claim to generalAPI correctness or futurearticlelicense from existence.

Ifqualified, LR098's separately registered ONE fulltextXML request may become
ready under its originalcap; ifnotqualified, LR098body remainsNOTREADY and
unusedrequestcloseswithoutrescue. LR099doesnot increase LR098managedqueries,
retrievalcap or directarticlecap. No native/captiontruth/images are admitted.

CPU/networkexpectedunder1minute, hard600s/phase/outputunder16MiB. Guardand
STOPphysicalDisk154/NTFS140. Plainlanguagereport/localcommit, sealafterclosed
logs. No GPU/Azure/install/reset/contact/publication. Userroughly1%goalcontinues.
