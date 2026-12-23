# LR100 — One prospective public full-text endpoint candidate

Prospective16October2026. LR098 closes with verified identity/abstract/captions
but no body; its documentation-gated request was nevermade. LR099WADLcandidate
returned404 and staysCLOSED. This explicit operational follow-up changes the
access criterion: test one standard public API URL as a CANDIDATE, and validate
its own returned article/DOI/title. Do not claim API documentation was read.
No oldscope succeeds retrospectively. Source/PMCID/DOI unchanged; no plantname,
image/folio/label selection changes and no native model/exposure.

Candidate exactURL, constructed from the known public service pattern and
primary-record identifier (routeavailability UNVERIFIED beforeGET):
https://www.ebi.ac.uk/europepmc/webservices/rest/PMC3158695/fullTextXML
This is the official repository's ordinary public API, not an alternate
proxy, credential/challenge bypass or old blocked PMCbrowser URL. ONE GET,
no retry/alternate route/query/format, timeout60s/cap8MiB/chunk65536. OP005
qualified HTTPResponse.read1 preserves entity/errorgraphs; rawstatus/headers/
URL/UTC/hash retained. Require HTTP200/clientEOF/declaredlengthmatch(ifpresent),
validUTF8XML and exact primaryarticleidentity before bodyadmission. Failure
closesroute; no guaranteeofavailability/generalAPI correctness or legalstatus.

Before GET freeze acquisition/JATSparser/tests. >=12sourcefreefixtures verify
front article-id identity (not reference DOI), title-whitespace/en-dash identity
comparison only, metadata/author/permission extraction, whole orderedtextnode
ledger with unicode/whitespace/inline-tail/figurecaption preservation, malformed
and duplicatefront metadata, externalDTDdeclaration recorded without fetching,
inlineentity/subset or externalentity resolution rejected. No silententity,
spelling or sourcebytes repair. Rawbytes preserved regardlessparseoutcome.

JATS often declares an external DTD: permit that declaration as source metadata
with parameterentity parsing disabled and externalentity handler rejecting
resolution; no network/DTD/XInclude/schema load. Reject internalDTDsubsets or
entity declarations. A declaration alone is not execution. StandardXML/numeric
references only; undefinedentities fail, not silently replaced. Preserve raw
declaration/identifiers/license text and all lexical text nodes/path order.

Identity: front article-meta PMCID/PMC id canonicalized with optionalPMCprefix
must equalPMC3158695, DOIexact(case-insensitive)10.1093/aob/mcr182, titleequal
knownprimary title after whitespace folding and en-dash→hyphen FORIDENTITYONLY.
Keep raw forms unchanged in ledger. Metadata classes/physical captions are not
silently normalized into modern names. No tokenization/model/corpus fitting.

After acquisitionfreeze outputs then independent audit using a differentXML
parser to rebuild every text/path/id/permission record and rawhash. Secure
preflight required; no externalresources. Auditcodefrozen separately. Reading
scope (ifadmitted): exact bodysections/paragraphs/figurecaptiontext and methods
review, no figurepixels. Keep author claims versus own inferences explicit;
do not assert blindbotanicalaccuracy, literaltruth, f106vconfirmation or Voynich
meaning. No transferofpublishedname into nativescript. Ifrights restrict later
publication, preserve source statement; do not publish/contact.

CPU/networkexpectedunder2minutes, cap600s/phase/output32MiB; guard andSTOP
physicalDisk154/NTFS140. Plainlanguagereport/preservefailures/localcommit,
sealafterclosedlogs. No GPU/Azure/install/reset/newnative/protectedtext/image.
Source acquisition itself is not a research breakthrough; progress requires
reviewing what the actual evidence supports. Userroughly1%allowance goal.
