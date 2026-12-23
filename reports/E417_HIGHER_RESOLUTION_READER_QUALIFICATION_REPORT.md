# E417 — Higher-resolution whole-line reader pipeline qualified before learning

R1–R4 PASS. Same32 already exported nominal TRAIN rawimages/targets/alphabet, full grayscaleBILINEAR resizing toheight64 andwidthcap2048. Existing Reader firstpool(2,2) restores outputT=floor(W/2); no crop/mask/removal of exterior/threshold/deskew. All32 targets now feasible, T169–1003/maxW2007. OriginalE402 statuses retained, includingrow16 originalT103<min110 failure; its newview is a separately declared intervention, not a regrade. E405height32/finerstride1blankfailure unchanged.

Independent systemPython source redecoding verifies everyrawhash/sourcegeometry/derivedpixelsha/uint8view/role/target/formula exactly. No newParquetdecoder, extra source row, nativeimage, protectedvalue ormanualgraphicview. Earlier singleprimedrow2inspection remains the only manualCATMuSview. Higher resolution pluschangedwidthpooling is a joint intervention, not a pure isolated-resolution causal test; blackexterior function/cause stillUNKNOWN.

Seven scientific fixtures pass. Nine source-free fullbackwardchains atheight64/width34,57,83 cover ordinary/repeated/empty targets. CPU64network+CPU64CTC reference, CPU32network+CPU64CTC andGPU32network+CPU64CTC all pass six full loss/logit/input/logit/parametergradient comparisons atunchangedabsolute1e-4. Independent qualified NumPyCTC maximumdelta 2.9493736120045355e-08; samehardware replay ofallnine complete chains is exact(maxdelta0). Initialseed/state/input arrays and everygradient retained. This is finite numerical qualification, not recognition or generalization; E403's oldgradientfailure andE404's distinct policy remainpreserved.

Two source-free longshape GPUupdate timings(height64/W2007/T1003/C52) are 0.125798s/0.052813s, with finite losses/nonzero gradientnorms. Torch allocatedpeak 127519744bytes/reserved 136314880bytes; wholedevicepeak unmeasured and no futureduration guarantee. SystemCP313.15/PIL andTorchCP312.14/NumPy2.3.5 runtimes remain separate; no CP313ArrowimportintoTorch. Numericalproducer3.39seconds, physicalguards2.94/8.94/2.97/6.98secondsallclean. NoAzure/download/nativeexposure.

Next separately freeze fixed80epochs/paired-mispaired controlled knownscript learning onthese32newviews andunchangedlabels. Botharms sameinitialweights/order/budget/objective/backgroundcontrols; requirepairedCER<=0.60, pairedadvantage>=0.20 andblankbackgroundrefusal, fixedendpoint/protectedclosed. Notifymachine-on duration/storage/checkpoints beforelaunch. Better feasibility/numericalaccuracy alone cannot justify reading or opening protected evaluation.

## Plain-language explanation

**Question.** Can we give the reader more image detail without introducing timing or calculation errors?

**Approach.** We doubled the image height and adjusted horizontal pooling to keep roughly the same number of prediction steps. We checked every derived image and compared calculations on small synthetic examples across CPU and GPU.

**Findings.** All32 known-text lines fit the timing requirements. The numerical checks passed and replayed exactly. The larger images are ready for a controlled learning test.

**Limitations.** We have not shown that this reader can recognize medieval writing. Several pipeline choices changed together, and the effect of the dark exterior remains uncertain. These are known-script controls, not Voynich translations.

**Next step.** Train identical readers with correct versus deliberately incorrect image-label pairings. Compare their fixed final performance and blank-image behavior before trusting the visual model.
