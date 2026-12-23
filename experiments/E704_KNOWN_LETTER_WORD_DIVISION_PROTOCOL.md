# E704 — Prospective word-division control with oracle letters

Separate layers: correct letters do not establish word divisions. Test frozen
E700 WORD_SPACE_M2 with qualified E703Viterbi-only reader on NEW fixedsource
starts180000/200000, exactly240E653WORDcandidates each. Known letters are supplied
explicitly; only referencecut labels are hidden. This is NOT keyrecovery,
native reading, blinddata or model rescue. Whole sourcealreadyexposedDEVELOPMENT.
No model/alpha/order/alphabet/wordcount tuning after outcomes.

Before sourcevalues, freeze models/code and training-derivedbaseline period:
roundhalfup(87574letters/20000words)=4 from E700DESIGN. Construct letterstreams by
joining unchanged projectedWORDs, preserve rawspans/cuts. ExistingWORDtokenization
defines referenceboundaries; no claim it is an independently certified linguistic
word convention. Unseenletters=>NOT_READY, no expansion/resampling.

Predictions: (1) PRIMARY firstlexicographic best Viterbicuts, with full tiecount
and firsttwo witnesses kept; (2) fixed-period4internalcuts; (3) nointernalcuts.
Allcuts include finaln; zero/one space betweenletters, noleading/trailingspace.
The secondbestwitness, if present, is descriptive only, never a selectedaccuracy
rescue. Predict eachmethod from letters/model/periodonly, no referencecuts or
originalwordcount. No sourcevalues usedfor modeltraining or baselinechoice.

Freeze predictionoutputs before labelcomparison. Evaluate internalboundary
TP/FP/FN, exact rational precision/recall/F1, matchingtokenSPANcounts and whole
cutlistequality. Precision/recall undefined when their denominators zero;
F1undefined onlywhen2TP+FP+FN=0. Reportmicro sums acrosswindows, no forced0/0.
TokenSPAN includes absolute(start,end) offsets, so repeatedwordforms are distinct
occurrences. Compare teacher originalSPACE-joinedstring probability with the
global maximum EXACTLY: equality proves teacher is one best rendering evenif
absent from two savedwitnesses. A lower score proves referencecuts are notbest
underthismodel, not linguisticallyincorrect. Do not infer whole-tie-set accuracy
from two examples. No successrate/accuracyimprovementpredicted.

Register/test new metriccode with>=12sourcefreefixtures and independent cutset/
token-span checks before actualevaluation. Independentaudit reconstructs all
selectedsourceE651rawbytes/WORDs and referencecuts, verifies modelhash unchanged,
reads fromunspacedrequests, recomputes exactmaximum/count/witnesses using E703
backward oracle, directteacherstringprobability, baselines and everymetric.
Do not import producerreader/metrics in independentauditor.

CPUexpectedseconds,120sphase stopcheckbetweenwindows/64MiBoutput; checkpoint each
window, marker cache/E704_STOP_AFTER_CURRENT_WINDOW. Any unprocessed/NOT_READY
retained. Liftperprocess exactinteger decimaldigitlimit if needed for bounded
internal rationalrecords; no probabilitychange. No budget/model/precisionrescue.
Plain report/state/localcommit; futuredeciphermentstillrequires correctkey/
language/semantics. No native/protected/newsource/image/GPU/Azure/contact/
publication/reset. STOP physicalDisk154/NTFS140 immediately.
