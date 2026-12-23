# E418 — Higher spatial resolution leaves the fixed reader blank on known medieval lines

Execution audit PASS; reading readiness FAIL. P1/P4/P5 PASS, P2/P3 FAIL. Fixed80epochs/10,240updates/17checkpoints complete. Same32 TRAIN labels/alphabet/source roles, exactE405 initialweights/seed/orders/Adam/objective/target frequencies/donorrotation7, E417 fullheight64views/Readerwidthstride2. Bothpaired andmispaired endpointsource decodes are empty on32/32lines:4,446 edit errors outof4,446 rawcodepoints, CER1.0/0exactlines. Eacharm alsoempty on32white/32medianconstant probes. InitializationmatchespriorCER0.9943769681 withonepredictedcodepointperline.

Independent audit checks all10,240draworders/rowroles/donorassignments/finitecosts/nonzero gradientnorms, all17checkpoint hashes/modelparameters/structuraloptimizerstepcounts, and384 initial/endpoint source/background GPUemissions. Everylogit exactlyreplays(maxdelta0); independentlyqualifiedNumPyCTC per-targetloss maxdifference 1.0658141036401503e-14. Modelinitialization exact/repeat-aware newfeasibility all32/one-to-onedifferent-target donor valid. Full10,240gradient/optimizertrajectory replay notclaimed; thisaudit validates recorded execution/endpoints, nothistoricaltruth orfuturelearning.

Finalepochmeansource loss3.0612892341 paired versus3.2558691667 mispaired, despiteidenticalCER1.0. A lowerloss withoutany decodedcharacters isnot reading success. E405originalheight32/finerstride1 alsoallblank; thisseparatelyregistered higherresolution/widthpooling intervention didnot resolveblankcollapse underthesefixedconditions. Itdoesnot establishthatresolution hasnoeffect generally, isolateallcauses, or showcorrectsourceannotationassociation byvisualtruth. Blackexterior cause/function UNKNOWN; no automaticpixelremoval, labelnormalization, longer-runretuning orbestcheckpointselection.

Producer328.76seconds(~5.5minutes)/guard334.31seconds, fasterthan8–20minnotice andwithin40mincap. Producerartifacts60921554bytes; Torchallocatedpeak160687616bytes/reserved180355072bytes, wholedevice/RAMcontinuouspeaks notmeasured. Independentguard14.95seconds/clean physicalevents. Thirteenscientificfixtures pass beforetraining, distinctCP313images/CP312Torch2.6cu124ABIs remainintact. Allrawsources/oldfailures preserved; noadditionalcodec/manualimage/native/protectedresearchvalues/GPUjoboverlap/Azure/download/contact/publication.

No protectedevaluation isopened, andno nativeunit/key/language/sound/meaning isadopted. The restrictednative lexical results E414/E416 andarbitraryblock E412 ambiguity remainunchanged. Next seek a discriminating diagnosis ofknown-reader preprocessing/objective/optimization ratherthan treating moredetail orlossreduction asrecognition. Primary sourcepreparation documentation isnow separatelyregistered LR047; generalmask behavior mustnotbeassumed exactsourcepixeltruth. A known pretrainedmodel's provenance-aware TRAIN-only canary may alsoinformimplementation readiness, butrequires separate source/runtime/acquisition scope before use.

## Plain-language explanation

**Question.** Would clearer images help our reader learn these known medieval lines?

**Approach.** We trained two identical readers on the same32 lines: one with correct labels and one with deliberately mismatched labels. The images had twice the earlier height. We kept the training schedule and final evaluation fixed, then checked the saved results independently.

**Findings.** Both readers still output nothing for every source line. The correctly paired reader has a lower training loss, but that did not produce readable characters. The larger images did not solve this failure in the tested setup.

**Limitations.** This is a failure of our current controlled reader, not evidence that the known text or Voynich manuscript is unreadable. The reason is still uncertain, and several image-processing and learning choices need targeted diagnosis.

**Next step.** Check the documented preparation of these images and design a test that separates likely causes. Keep the failed run intact and require actual character recovery before trusting visual interpretations.
