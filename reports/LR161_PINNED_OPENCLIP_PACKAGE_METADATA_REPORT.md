# LR161 — Proposed OpenCLIP release metadata; wheel bytes still unverified

19October2026. CLOSED. Registration82d16f411; qualifiedreleasea2f06accf.
P0 PASS_SCOPED_PROVENANCE230; P1 PINNED_CANDIDATE_PACKAGE_METADATA;
P2 EXACT_WHEEL_DESCRIPTOR_ONLY;
P3 NO_PACKAGE_BYTES_INSTALL_MODEL_OR_NATIVE_ADMISSION.

## Plain-language explanation

**Question.** What dependencies and exact downloadable file does one proposed
OpenCLIP version declare, so a future BioCLIP control can use a fixed runtime?

**Approach.** We registered version2.24.0 as a candidate, then made one exact
public PyPI metadata request after source-free checks, a committed release and
a verified launch permit. Two separate implementations checked the retained
JSON and complete selected metadata projection. No package file was downloaded,
read, installed or executed.

**Finding.** The response identifies open-clip-torch2.24.0, declares Python>=3.7
and21requirementstrings including training extras. It lists one exact
open_clip_torch-2.24.0-py3-none-any.whl:1,497,056bytes, notyanked, declaredSHA256
2537dbe76c8008caa46652bc97cb32bceeae56baff6289e7b4eb22539a80c801.
One sourcearchive is listed separately and was not selected. All three metadata
predictions hold: releaseidentity exists, a unique fixedwheel descriptor is
present, and dependencies expose additional readiness work.

**Limits.** This version is our prospective candidate, not an established
BioCLIPauthors' pin, latestrelease or provencompatible runtime. Most dependency
versions remain unspecified. Extras/markers were not resolved. The source
licensefield is an emptystring andlicense_expression isexplicitnull; neither
establishes terms. A py3-none-any filename and sourcechecksum do not verify file
bytes, archivecontents, Windows/CPU compatibility, safeexecution ormodelability.
No package/readmebody/code inspection occurred; projectlinks areunfollowed.

**Next step.** Separately register exactwheel byteacquisition and verify its
size/SHA256 independently, then inspect bounded archive metadata/license and
the relevant preprocessing/loading/tokenizer code before any installation.
Read selected existing dependency metadata to plan a frozen local runtime;
do not ask a package resolver to choose unspecified latestversions. E856's
control is still a design, not an executed evaluation or native admission.

## Exact source and complete dependency strings

OneGET https://pypi.org/pypi/open_clip_torch/2.24.0/json returnedHTTP200/
33,333bytes; rawJSONSHA25682e7300ff54f6ac732e1c9643b77557870790fd1503a8b6b3a7957faed194977.
No redirects/retries/substitute source/cookies/credentials/proxy inherited.
Originalheaders/transfer/errors/body/UTC retained underdata/raw/external_methods/
LR161 andresults/LR161/v1/run. Ignoredrawpolicy unchanged/no cloneavailability
promise. No separate externalchecksum oracle orsignedpublisherhistory.

Declaredrequires_dist strings are retained in originalorder, without trimming,
specifierresolution ortraining-extra elimination:

```text
torch >=1.9.0
torchvision
regex
ftfy
tqdm
huggingface-hub
sentencepiece
protobuf
timm
torch >=1.9.0 ; extra == 'training'
torchvision ; extra == 'training'
webdataset >=0.2.5 ; extra == 'training'
regex ; extra == 'training'
ftfy ; extra == 'training'
tqdm ; extra == 'training'
pandas ; extra == 'training'
braceexpand ; extra == 'training'
huggingface-hub ; extra == 'training'
transformers ; extra == 'training'
timm >=0.9.8 ; extra == 'training'
fsspec ; extra == 'training'
```

Originalrequires_python is>=3.7, not the syntheticfixture's>=3.8. The selected
localtorchvenv's rememberedversions are not a runtimecompatibilitytest. Source
projectURL points to the upstream OpenCLIP project's supplied GitHublocator (exactsource
URL retained in projection); it was notfollowed, and doesnotestablish release
lineage/authorship. Description/readmebody was intentionallynotreviewed.

## Selected asset descriptor, unfollowed

https://files.pythonhosted.org/packages/d9/d2/6ae2ee32d0d2ea9982774920e0ef96d439ee332f459f6d8a941149b1b4ad/open_clip_torch-2.24.0-py3-none-any.whl

Descriptoronly: filenameopen_clip_torch-2.24.0-py3-none-any.whl; bdist_wheel/py3;
requires_python>=3.7; size1497056; explicityankedfalse; sourceSHA256above.
The separate sdist is1,479,567bytes; it is not an
alternate wheel or fallback. No URLfollowup/ZIPparse/codeimport/licenseinference.
Allfield-presence flags retainmissing-versusnull distinctions; no rawversion,
case, marker, checksum orsourcefield silentlychanged.

## Scientific correctness, release and operations

66 source-free cases/13unchangedHTTPResponseframingtests/seven stageddriver
cases/fivestrictbyte readers/threerealprocesscontrols passed beforeGET. Cases
cover canonicalnames, wrongversions/requirements/Unicode/markers/nullpresence,
fieldcaps, exactwheel/tag/yanked/size/hash/URLconstraints, duplicatefiles, strict
JSON/HTTP/transfer/plan negatives, same-command failed/missingentityaudit,
deadline, corrupted selectedhash andreleasegate refusals. Syntheticnetwork
receipts are explicitlylabelled, neverrealrequests. The actualnetworkworker
refuses qualificationpaths andrequires exactURLauthorization+completedpermit.

Freeze204projectbindings/nineselectedruntimefingerprints/fourgit-show
registrationbytechecks completed0 beforelocalreleasecommit. The selectedTLS/
stdlib runtimefiles were freshlyrehashed fromknownpaths, not a completeOS or
truststore inventory. Separate gate verifiedcommittedfreeze exactbytes and
completedcleanguard; permitcompleted beforeactualnetworklaunch. Actualpipeline
andoriginalindependentfinal completed0; one original 4020-scalar ASCII
summaryCOMPLETE/pairedexclusiveintent/strictbytereturn. No secondview/shortening.
SmallmetadatarecorderuseddirectbasePython/no separate guardclaimed. Actual
guards report no monitoredDisk154-NTFS140stop/events; allownedchildrenended,
not globalstoragehealth orstrictwireframingproof.

E855originalpartial/missingfreeze-run-final remainabsent; total12originalP0
partialscopes unchanged. E853negative/E854exploratory/E856prospectivedesign/
physicaltitleVOLXI1797-vsAPIconflicts preserved. No packagebytes/installation/
modelweights/inference/sourcepixelviews/nativeprotectedbody/features/statistics/
training/holdouts. E847conditionalpublicreservedf57validation/f93testflags/
exclusions/rawframeuncertainty/unlocatedexamplesUNKNOWN/nopristineclaim retained.
Rawchecksums/separatewitnesses/uncertainty/frozenresults/splits/LFS/commitmap/
closedscopes unchanged. No push/publish/contact/Azure/reset.
