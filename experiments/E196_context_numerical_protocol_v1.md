# E196 — Frozen same-parameter horizontal-context numerical qualification

## Question and exposure

Can near(1,1,1) and wide(1,2,4) horizontal convolution dilations, sharing7696parameters/initialstates, be calculated and differentiated correctly before any learning comparison? Reuse oldLocalReader's parameter initialization/shapes; a new subclass changes only named horizontal dilation/padding, preserves height geometry/strides and canonicalC inputs. Near receptive span7, wide15columns; both yieldTframes from32×2Tinputs. Oldmodule/checkpoints/reports immutable. No historical/native/CAL/FINAL/unselected/author-test content, pretrainedweights orlanguage/soundmapping. Generatednumericqualification only, notglyphlearning/readiness.

## Fixed grid and math

Two configurations×widths8,34,338×positive/emptytarget =12points. Inputs independently RNGseed196001+width uniform[0,1] withshape(1,1,32,width), canonicalCfloat64. Positive targets width8:[2,2], width34:[2,3,3,4], width338:[2,3,4] repeated13 (39labels); emptytarget[] separate. Initialseed196003 witholdF32parameterinitialization; CPUdoublepromotes thoseexactF32values, GPUfloat32retains them. CPUdoubleCTC/explicitfeasibility/zero_infinityFalse, factor1/targetlength or4/T. Do not confuse randominput/emptytargetnumericcases with physicalblank-paper controls.

A directNumPy three-layer convolution/backprop and separategraphCTC computes reference logits/loss/input/parametergradients. CPUdouble module is required withinabsolute1e-10 forallarraysandloss; GPUfloat32 within1e-5, includinginputrounding. NoGPUCTC. Save everygeneratedinput/parameter/reference/actualgradient array and12pointrecords. CPUphase qualifiesbeforeGPUphase; source-freeonly. Fourfixed normalizeddirectionalchecks perpoint (twoparameter-only/twoinput-only), epsilon1e-6, symmetricdifference ofdirectNumPyobjective comparedtoanalyticalderivative, scaled error<=1e-6. All48checks required, notselecteddirections. Preserve originalfailure beforeanyversionedamendment.

20scientificfixtures:8newcontextgeometry/parameteridentity/invalid/functional/full-gradient/emptycases plus12existingE189pixel/graph/torchfixtures. TestsCPUfirst. Longwidth338gives169frames; exactsameparameterbudget, noarchitecturewinner or changedoptimization fromqualification.

## Qualification updates and replay

SixGPUfloat32models(config×width), identicalinitialparameters; threefixedqualificationupdates permodel: positive,empty,positive.18total, oldAdam.001/.9/.999/eps1e-8/foreach/fused/amsgradoff andglobaldoublegradientclip5. This checksgradient-to-optimizer plumbing onrandom numericinputs, notdatasetlearning. SavefullP/m/v/stepstates at0/1/2/3andall18objective/norm/steprecords. Independentfunctionalforward/updateorchestration mustmatchallrecords/fourglobalstatesbitexact, canonicalC source tensors. SharedTorchprimitive/Adamlimitationsexplicit; directNumPywholechain/manualderivative supplies independentarithmeticevidence.

## Independent verification, limits and reporting

Verifier regeneratesinputRNG andoldroundedparameterinitialization explicitlywithoutmodelconstructor, checksallarrays/parameters/pointrecords/directCTCloss/gradienttolerances/48finitechecks andreplaysGPUfunctional18updates/fourstates. Itdoesnotimportworkeroritscaseorchestration. DirectNumPyreference module isshared/recomputed; cross-implementationqualification isNumPyversusTorch, notthreeindependentgradientlibraries. ExistingindependentCTCscalar fixtures qualifiedsamegraphreference. Allruntimes/priorseals/rawruntimehashesverified. NewqualificationPASSrequiresall20fixtures/12double/12GPU/48directions/exactreplay; it doesnot assertwidercontext improvespracticeorVoynich.

CPUthenbriefGPU expectedunder5minutes/under30MB, less256MBallocatedCUDAgoal/contextadditional; noextendedtraining.900secondoperationalcapcheckedperpoint/update, preservepartialoutputs/incompleteflagandnoPASS ifcap. Storageguardstopsnewdiskfault. NoAzure/newpackage/sourceacquisition/reset/contact/publication. Freezeprotocol/code/exposure/localcommitbeforefullpointgrid/GPUupdates. Reportplain-languagequestion/approach/findings/limits/nextstep. Onlyafterqualification maya separatelyregisteredsource-freelearningorhistoricalFITcomparisonbeconsidered; preserveE191fit/refusal/transportfailures andE194acceptancefailures.
