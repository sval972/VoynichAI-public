_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E851 — PDF counts/boxes and XML leaf metadata only

19 October 2026. Register before new code or actualartifact parsing. No network,
rendering, OCR, pagecontent extraction, image decode or model/native input.

## Plain-language question and fixed sources

Do two PDFmetadata implementations and two XMLstructural readers agree on the
container and page/leaf inventory needed for a later fixed physical review?
Do counts agree with each other and the prior sourceimagecount229? This is file
coherence, not physical edition, pagealignment, botanical identity or translation.
Source date1787 vsdescriptionVol3published1790 remains unresolved until physical
evidence. A count match cannot certify leafNum-to-PDFpage mapping.

Exact E850byteeditions:
data/raw/external_articles/E850/book.pdf,4008040bytes,
SHA2569470222a4ef0123c0fe3b8dabee6214c49f42494f2f00e9fc016123b01af4b3f;
data/raw/external_articles/E850/scandata.xml,68828bytes,
SHA25626a4ad04872d88dbc36073d57b4980cf43ae9e603916fb5fc99c7104373fea5d.
SeparateoriginalPDF/derivativeXML from sameGoogle/Harvard-attributed digitization,
not independentbook/botanical witnesses. BothhistorylookupsUNKNOWN; manualE850/
LR160review establishes prioracquisition/no semanticbody-or-pixel review there,
not globalfirstuse/pristine. Keep all oldsource/access/reader/crop scopesclosed.

## Fixed PDFmetadata scope

First Poppler pdfinfo -enc UTF-8 -box exactPDF, owned<=30s. Preserve stdout/
stderr/exitcode/rawbytes. Require single unambiguous Pages field1..512 and
Encrypted:no before starting pypdf; encrypted/failed/ambiguous =>no pypdf
password/decryption/parameter rescue. If probequalified, native pdfinfo
-enc UTF-8 -f1 -lN -box for ALL Npages, owned<=30s. No pdftotext/pdfimages or
renderer and no sourcecode/JavaScript/action execution.

Independent pypdf6.10.0 in alreadyavailable bundledPython, strict=True,
allpages1..512; no metadata countforced to229. Collect ordinalPDFpage index,
MediaBox[llx,lly,urx,ury], CropBox, rawrotation and UserUnit(defaultonlyPDF's
specifiedmissingdefault1). Require finite positiveboxextent/coordinatesabs<=10000,
rotationinteger multiple90 and UserUnit1 for qualified geometry. Preserve
diagnostics/unsupported metadata instead of editing source or switchingstrictness.
No extract_text/images/get_data/textstring/annotationcontent enumeration.

Compare counts exactly; PDFrotations modulo360; eachboxcoordinate difference
<=0.0051point, fixedbefore source because pdfinfo -box prints2decimalcoords.
Keep native roundedtokens and producerfullnumericvalues separately, no source
rounding overwritten. MediaBox and CropBox are separate; do not silently choose
a crop or derive exactpixelcounts from roundedreference boxes. Only a later
frozen render protocol may selectbox/DPI/caps. Nonzero native sourceparse exit
is recorded as sourceNOT_READY with complete localreceipt; missing/failedowned
stage/deadline is technicalPARTIAL, never hidden as a successful checker.

## Fixed XMLmetadata scope and parser limits

ExactrawUTF8/scalar bytes<=131072; reject anyDOCTYPE/ENTITY declaration before
parsing, no externalentity/DTD/XInclude/network resolution. ET producer(BASE)
versus minidom reference(BUNDLED), both underlyingExpat/sharedparserlimitation
explicit. Require no-namespace rootbook, exactlyone directpageData,1..512direct
page children; totalnodes<=50000/depth<=64. Unsupportedstructure=>NOT_READY,
no namespace stripping/schema fallback. No bookOCR/transcription/naming analysis.

For ALL page records in sourceorder retain ordinalXMLindex, parsedleafNumattribute
or null, separatederivedinteger iffASCIIdecimal1..6digits; no whitespace/case/
ordinal repair. Keep each direct pageType/pageNumber occurrence, simpletextonly
value(or explicitnested/ambiguous/missing flags). Do not choose firstduplicate,
filter Delete/blank/cover leaves, trimtext, infer printedpage/plate numbers or
associate plantnames. Emptytext distinctfrommissing. ParsedXMLtext/attributes
obey XMLparser entity/EOL rules and are NOT claimed as byte-verbatim quotes;
raworiginalchecksum preserved as authoritative separate artifact.

Report duplicate/absent/nonintegerleafNum and whether rawsourceorder happens to
be numeric0..M-1, without editing/deduplication/alignment. Compare PDFN/XMLM/
priorAPIimagecount229 as separate counts. ALWAYS leaf-to-PDForderalignment
UNVERIFIED_REQUIRES_FIXED_PHYSICAL_PAGE_CHECK, evenif allcounts/ordinals agree.

## Predictions, summary display and scientific gates

Predictions: PDFcount and XMLdirectpagerecordcount both229; PDFboxmetadata agree
within frozenrounding tolerance; XMLprojections agree. Negative/mismatch preserved,
no source/subset/pagefilter/offset/tolerance/strictness rescue.
P1PDF_XML_METADATA_ONLY ifall sourcechecks agree elsePARTIAL_OR_UNSUPPORTED_METADATA;
P2COUNTS_COMPARE_ONLY_ALIGNMENT_UNVERIFIED always; P3NO_TEXT_PIXELS_EDITION_PLANT_MODEL_NATIVE.
Positivepermits only separatelyregisteredfixedphysicalreview, not control/model.

Complete metadata arrays retained/hashbound. Oneoriginalpost-final ASCII summary
<=16384scalars: statuses/counts/coherence/boxranges, first8PDFgeometryrows, first8
XMLrecords, fullpageTypefrequencytable and atmost16metadataTitle-like leafindices
(explicitmetadata, not inferredphysicaltitles); overflowtitlelist=>UNKNOWNnot
arbitrary truncation. No fullbooktext or XMLdump. Exclusiveintent/pairedCOMPLETE-
PARTIAL-TRUNCATED; oversize/incomplete stops/no shortening/secondview.

## Qualification, preservation and operations

Register/localcommit/source-free schema/type/count/bounds/boxrounding/rotation/
XMLDTD-entity-namespace-duplicates-emptytext/EOL/rawpreservation and sourceparse
negativecases; reuseknownsyntheticPDFfixturesfrom E847qualification(count20/21/22)
without editing originals. ActualnativePDFmetadata and pypdf fixture agreement,
ET/minidom agreement, stagedmissing/failed/deadline/corrupt and realownedprocess/
strictbyte readers before actualsource. Cleanprospectiveguards/freeze/runtime-
source/codebindings/localcommit; auto registrationcommit/fourgit-showbytechecks.
Originalindependentfinal once/no backfill/rerun. Preserve failures/additiveversions.
Scientific code agreement not externalexpertverification. PDFskill read-only;
no authoring/editing of sourcePDF or syntheticfixture originals.

newstorage<8MiBestimate. Allartifacts/TEMP/cacheprojectlocal/Disk154-NTFS140stop/
allchildrenended. Plain-language report/exposure/state/seal/localcommit. No new
environment/GPU/Azure/contact/push/reset. ElevenactualP0partials unchanged.
No localnative/protectedbody/features/statistics/training/calibration/holdouts;
E847conditionalpublicvalidationf57/testf93flags/exclusions/no pristineclaim/
rawframeunverified/unlocatedexamplesUNKNOWN. Preservewitnesses/checksums/
uncertainty/frozenresults/splits/LFS/localmap/closedscopes. Target29%,latest57%.
