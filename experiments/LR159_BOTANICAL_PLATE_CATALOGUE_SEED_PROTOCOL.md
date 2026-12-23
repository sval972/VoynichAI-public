_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR159 — One bibliographic catalogue query for a distinct illustration control

19 October 2026. Register before implementation or GET. Operational source
hypothesis: Curtis / Botanical Magazine / year1787. None of these metadata
fields establishes a verified book edition, individual plant or image asset.
No model weights, software or manuscript images are admitted.

## Plain-language question and why this follows

E849found no literal figure asset in the old retained herbal record, and that
source's access families remainclosed. Before building a classifier runtime,
seek a distinct documented botanical-plate source through bibliographic fields,
without choosing a plant that resembles Voynich pictures. The intended later
capability question is whether a fixed model's image-text behavior on known
drawings survives removal of visible names, with source-assigned labels and
copying/training-overlap limits explicit. A later printed-illustration control
would not establish medieval botany, naming or a native decipherment. No control
or classification is run here; this is at most a candidate catalogue identity.

## Exact one-query plan

Literal request in data/metadata/LR159_query_seed.json, prepared withoutnetwork
and historychecked before registration. Exactly:
https://archive.org/advancedsearch.php?q=title%3A%28%22botanical+magazine%22%29+AND+creator%3A%28Curtis%29+AND+year%3A1787+AND+mediatype%3Atexts&fl%5B%5D=identifier&fl%5B%5D=title&fl%5B%5D=creator&fl%5B%5D=year&fl%5B%5D=date&fl%5B%5D=volume&fl%5B%5D=collection&fl%5B%5D=mediatype&sort%5B%5D=identifier+asc&rows=5&page=1&output=json

VoynichAI bounded botanical plate catalogue research;
Accept application/json; Accept-Encoding identity. Entitycap512KiB/socket45s/
ownedrequest90s/entity30s/pipeline180s/final60s. No redirects/retries/additional
query/parameter/header/client/title/year/host rescue, auth/cookies/login, links,
metadataofselecteditem/files/images/PDF/OCR/weights/install/model/native.
Preserverawbody/headers/transfer/errors/hashes, no externalrawchecksumoracle or
strictwireframingclaim. Zeroresults/ambiguousrecords remainvalidnegativeresults.

Require strictUTF8/JSON/scalars, rootobject/responseHeader.statusinteger0(notbool),
responseobject numFoundinteger>=0/startinteger0/docslist<=5 and numFound>=len(docs).
Returned records projected in originalsource order, no reorder/duplicatevotes.
Eligibility only exact mediatype stringtexts, safeASCIIidentifierfirstalnumthen
alnumunderscore-dot-hyphen1..100chars, yearint1787(notbool)orstring1787, title
contains wordphrase botanical whitespace magazine(caseinsensitive), creator
contains wordCurtis(caseinsensitive). Title/creator string orlist<=10strings,
each<=512Unicode scalars,total<=2048; invalid/oversized givesnoteligible. No
date-to-year inference, stem/synonym/edition guessing. DuplicatedeligibleIDdoes
not countagain. First returned eligible record only selected as next candidate;
not globallyfirst/verifiedvolume1 or independentbook identity. Other records
retained with reasons, not discarded. Volume/date/collection remain source
metadata, eachprojectedstrictJSON<=4096ASCIIbytes orUNKNOWN_RAW_PRESERVED_FIELD_LIMIT.
SearchAPIecho parameters are metadata, not proofserverselection is flawless.

Prediction: >=1eligiblemetadata candidate among atmostfive. Ifnot, closewithout
queryexpansion. P1CATALOGUE_METADATA_ONLY, P2CANDIDATE_IDENTIFIER_ONLY ifselected
elseNO_CANDIDATE_OR_NOT_READY, P3NO_BOOK_FILES_IMAGES_MODEL_OR_NATIVE_ADMISSION.
No source-assigned species/label/imageavailability/terms/trainingindependence
admitted. Onepost-final originalASCIIprojection<=16384scalars, exclusiveintent/
pairedCOMPLETE-PARTIAL-TRUNCATED; oversized/incomplete stops/no secondviewrescue.

## Source history, qualification and operations

LiteralhistorylookupUNKNOWN; boundedmanualreports searchforBotanicalMagazine/
Curtis/BHL found no priorbookcontrol, not globalfirstuseproof. BHLreferences
in LR143Bandinicatalogue and E122lexicalURLbhl are unrelated; closedhistorical
source families stayclosed. Newtitlequerydependentcatalogueevidence, not botany.
Register/localcommit/source-free selector/type/duplicate/zeroresult/bounds/JSON/
queryencoding/projection tests, stagedgood/refusal/missing/failed/deadline/corrupt,
actualownedprocess and strictbyte readers. Cleanprospectiveguards/freeze/code-
runtime-sourcebindings/localcommit beforeGET; independententity beforeproducer
parse, independentselector/final once/no backfill/rerun. Autoregcommit/4git-show
bytechecks. Preserve originals/additivechanges; plain-language report/exposure/
state/seal/localcommit. CPU<1min/elapsed<4min/newstorage<2MiBestimate; projectlocal
TEMP/cache/artifacts/Disk154-NTFS140stop/no nextstage. Allchildrenended/waited.
No GPU/cloud/contact/push/reset. ElevenactualP0partials unchanged.

No nativebody/images/features/statistics/training/calibration/holdout evaluation;
E847conditionalpublicvalidationf57/testf93flags/exclusions/no pristineclaim,
raw-frameidentityunverified/unlocatedpublicexamplesUNKNOWN. Preservewitnesses/
rawchecksums/uncertainty/frozenresults/splits/LFS/localmap/closedscopes. Weight
checksumLR158 remainsmetadataonly/no weightbytes. GoalACTIVEtarget29%,latest60%.
