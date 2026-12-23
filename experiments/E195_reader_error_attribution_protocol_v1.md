_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E195 — Exploratory attribution of frozen reader errors

Design prepared after E191 endpointmetrics are already seen, before any per-character alignment analysis. Alldiagnostic interpretation is exploratory adaptiveFIT, not fresh prediction. Launch only after E191 independent fullauditPASS and reportseal; freeze theirhashes atregistration. No new training/decoding/threshold/model/labels/pixel changes. Keep CAL/FINAL/native/unselected/author-test closed.

Question: are the frozen readers' errors predominantly omissions, substitutions or insertions; which declared32classes/positions have support and error; and how ambiguous is an optimaledit explanation? Use all2048E191outputs, all4arms×2decoders×176FIT+80generatedbackgrounds. Do not select successcases. Training targets are unchanged literal classIDs; no physicalglyph/soundcertification. Allgeneratedempty rows separatelyretained; no naturalblank calibration.

Prior E147 qualified marginal operation extrema on an earlier linear reader. E195 extends diagnosis to exact optimal-path counts and character/position attribution on the new frozen endpoint; it does not replace older extrema or claim novel edit-distance mathematics.

A single chosen minimum-edit alignment can invent a unique character-error story when repeatedcharacters permit multiple equallygood paths. Use unitLevenshtein distance, count every minimumcost alignment path as a distinct monotone gridpath, and average eventattribution uniformly across thosepaths using exact rational arithmetic. This uniform weighting is a diagnostic convention, not the true posterior overglypherrors. Preserve per-edge coordinate/operation/target/predicted IDs and integerpath numerators/denominators. Match/sub/delete/insert expectations must sum to editdistance forerrors and to both sequence lengths afterincludingmatches. Class/position support, insertedclasscounts, substitutedclasspairs and first/interior/last (singletondistinct) targetpositions are preserved as exact rationalaggregates. Zero-supportclasses haveundefinedrates, no division-by-zeroor silentremoval. No nativefinalform inference from knownHebrewlabels.



Independentverifier doesnotimportproductionalignmentmodule. On225smallcases, exhaustiveallpath enumeration givesexactmeans. On2048endpointcases, separatelywritten suffix/prefix shortestdistances identifyglobaloptimal successorgraph; forwardpush/backwardpull counts deriveall edgeweights independently. Checkallrationalaggregates, editdistance/lengthidentities/coverage/sourcehashes/priorseals. Sharedunit-edit definition is explicit; uniformalignmentattribution doesnotvalidateannotations oractualphysicalerrors. Reportplain-languagequestion/approach/findings/limits/nextstep.

CPUexpectedunder2minutes/under30MB, noGPU/Azure/newpackage. Storageguard stopsnewfault; preservepartial/failedruns. Freezeprotocol/code/inputs/exposure/localcommit beforecompletegrid/endpointanalysis. Continue5%allowancegoalafterresults; a diagnostic alone doesnot authorize anotherlongtrainingrun withoutconcretejustification.

