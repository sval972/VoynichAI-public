# E686 additive TIFF-frame adapter repair, before any image view

All8geometryfixtures pass. The originalpreparer then fails its extra
implementation assumption that aTIFFhasexactlyoneframe. The preregistered
protocol requiredrecordingframecount, not rejectingmulti-framecontainers.
Rawsource117410504bytes andalloriginalcode/logs/emptyVIEWSdirectory retained.
No sourcepixelshavebeenviewed. Storageguardclean, notDisk154/NTFS140.

Metadataonlyinspection records frame0 RGB5598x6987, matchingdeclaredmaster;
frame1 RGB160x200, reducedsubfiletype1. Do notdiscard/flattenrawcontainer.
AdditiveV2 selects explicitframe0, recordsallframemetadataandselectionreason,
retainsframe1unviewed, andwritesnewVIEWS_V2directory. Geometry/pixelchecks/
views/crops/source/thresholds/capsunchanged; no secondrequest orleaf.
Originalone-frameguard is notsilentlyedited. This fixes anunrequiredformat
assumption, not a failedreadability orbotanicalgate.
