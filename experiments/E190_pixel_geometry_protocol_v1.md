# E190 — Frozen source-free pixel/features × geometry-coverage learning

## Question and exposure

E186learned wide symbols but failed combinedwidth/gap transfer. E189qualified small pixel arithmetic/CPUCTC only. After fullarchitecture derivative/replay fixtures, compare two wholelocalreaders and two traininggeometrypolicies in an adaptive source-free2×2diagnostic. No historical/native/FIT-source/CAL/FINAL/validation/test/unselected/author-test images/text, externalweights/model/pickle or language mapping. Symbol IDs2,3,4,5 remain opaque. E186probes are already exposed and are reused engineering probes, not newindependentconfirmation. Preserve E186/E177/E174outcomes.

## Frozen data and architectures

Preserve all174E186generated rows/raster/features/targets/frames. Add variablegeometryversions of the same24FITtargets and white/noise8controls at missingwidthsT3/4, giving202endpointrows:24FITwide,24FITvariable,64wideprobes/64variableprobes (all4^3triples),13white/13noise controls. Reference counts52perFITgeometry/192perprobegeometry. Wide/variable recipes remain E186rules; clippednoise seed186100+T. Sourceorigin labels distinguish inherited rows and additions. No probe is fitted. Storeevery raster/41feature matrix/target before training.

Fourarms coarse_wide,coarse_mixed,pixel_wide,pixel_mixed. Coarse:41→105tanh→32,7697parameters, original41features includeconstantbias and firstlinearhasnoextra bias. Pixel:1→8 Conv3pad1stride1;8→16 Conv3pad1stride(2,1);16→16 Conv3pad1stride(2,2), tanhaftereach; flatten16×height8=128/time andlinear32,7696parameters. Inputink=(1-reversed32-highgrayscale/255), outputtimeT matchesoriginal2pixel frames. Initializationseed190003: pixelweights normal1/sqrt(fanin) andzerobias, coarse uses unchangedinitialize32 withH105. Eacharchitecture's wide/mixedpair shares exactinitialparameters. Wholearchitecture/initialization/receptivefield/channel differences prevent a pure isolatedfeaturecausalclaim; budgetcounts areapproximatelymatched, not identicalmathematics. Localreaders only, no recurrence/language model.

## Fixed training and outcomes

GPUfloat32 pixel/coarse operations; CPUdoubleCTCloss/autograd with gradients returning toGPU. Explicitfeasibility T>=targetlength+adjacenttargetrepeats; nozero_infinityerasure. TorchAdam lr.001 beta.9/.999 eps1e-8, foreach/fused/amsgradoff. Globalnorm computed fromdoublegradients, clip5; no mixedprecision/compiler/dropout. Runtime2.6cu124/determinism flags E189 unchanged.

300rounds. Eachround visits24FITindices with exactE186 default_rng(186003+round) permutation. Perindex armorder coarsewide/coarsemixed/pixelwide/pixelmixed; eacharm realthenmatchedwhiteempty. Widearm alwaysFITwide; mixedarm oddroundwide/evenroundvariable. RealobjectiveCTC/targetlength; empty4*CTC/T.48updates/round/arm,14,400each/57,600total. Saveeveryupdate loss/norm/step, allorders, fullparameters/Adamstates at0/every20/300. Endpoint300only, no earlysuccess/checkpointselection. Operationalcap1800seconds aftercompletedround retainscheckpoint/incompleteflag and forbidsendpointclaim ifbudgetincomplete. No silentresume/overwrite.

Greedyendpointall202rows×4=808outputs; preserveall808emissionmatrices, reference/selectedCTCprobabilities, metrics bysixroles and everypredicate. Primaryprediction: BOTHmixedarms jointly FITwide24/24exact,FITvariable24/24exact, wideprobeandvariableprobe edits<=9/192 (CER<=.05), all13whiteempty. Secondaryprediction: EACHarchitecture's mixed variableprobe hasatleast10feweredits thanownwidearm (>=5percentagepoint absolute improvement on192labels). Reportallfourarms and eachconjunct, even whenmixedreadiness orimprovementfails. Pixel-versuscoarse/noiseobservations remainfixedsecondarydescriptions without selectedwinner orhistoricalreadinessclaim. No tests foropaque-symbolmeaning.

## Numerical correctness and independent replay

31fixtures: fullreader9, E190contract4, E189pixelreference5/graphaudit5/torchchain2, symbol6. CPUfirst: fullCNNforward/allparameter/inputgradients agree withdirectNumPyspatialloops/explicitCTC; fourparameterfinite-differencecoordinates checked; coarse derivative matchesqualifiedoriginalformulas. GPUinitialforward and firstupdates replayfunctionalgraph/optimizerstateexactly. Thesequalifyfixed cases, notallpossiblehistoricalpixels.

Verifier independentlyreconstructs202rasters/metadata, preserves174oldarrays bitexact, scalarfeatures2e-16, width/target/roles; derivesinputtensors withoutdriverhelper. Sharedfrozen seedconstructor is explicit. SeparatefunctionalTorchforward and updateorchestration replayall57,600updates/objectives/norms/all16fullstates andendpointemissions bitexact withsamebinary/device/deterministicsettings. Torchprimitive/Adam are shared, notindependentautogradlibrary; mathematicalderivativeindependence is supplied bysource-freeNumPy/finite-difference fixtures. Independently explicitCTCgraph sums audit1,616reference/selectedprobabilities within1e-10 and recomputegreedy/editmetrics/predicates. Allpriorseals/rawwheelSHA unchanged. Preserveanyfailure beforeamendment.

## Runtime and next gate

Measured18frame GPUstep times: coarse.00285s/pixel.00497s; constantstep estimate225seconds training/451seconds training+replay, notlearningprediction. Advanceuserestimate10–20minutes includingcheckpoints/imports/verification, under100MBnewresults/2GBRAM/GPUallocatedunder2GB (drivercontextextra). Checkpoint20rounds, guard20secondsstopnewdisk154/NTFS140. NoAzure/publication/contact/reset. Freezeallcode/inputs/protocol andlocalcommit beforemaintraining. Everyreportplainlanguage. HistoricalFITtraining needsnewexplicitcontract aftertheseoutcomes; no newCALfitting/winnerselection. Continueactivegoaltowardaround5%remaining afterthismilestone.
