_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E321 prospective heldout predictions and ambiguous original-word mixtures

Run only after E320 independently sealed/committed. Freeze now before opening
its last64artificial outputs/world. Use all36unchanged E320posteriors at n1/8/64,
all8candidateprofile/keys, same sourcecounts/finiteoutputconditioning/B2/unitsx,y/
epsilon1/5/noR. No parameter/key/prior/seed/rate refitting or candidate selection.

Compute every candidate jointkernel K_h(w,y)=properEOSprior_h(w)*q_h(y|w)/T_h,
where T_h is its E320finite-output normalizer. Enumerate allsourcewordlengths
0..2*len(y), all15outputbins. Producer uses qualified exactword source/path
routines under E319explicit outputview; independent auditor uses original raw
mapped forwardpaths/countsource reference, no producer/view/source imports.
Summing K_h overwords must equal its conditioned outputprobability.

For each frozen trainposterior and every outputbin compute Bayesian one-word
joint mixture sum_h posterior_h*K_h, evidence by wordΣ, and exact conditionalword
posterior. Save ALLoriginalwordrows/lexicalmode/fullties/probabilities and wordpair
classes {w,swap(a,b)(w)}. Nonempty words necessarily have distinct relabelpartners;
exactposteriorpairs must equal and single-wordmaximum<=1/2. Emptyoutput uniquely
emptyword conditional1. Wordpair probabilities can be larger but are not letter
meanings/translation. No originalwordtargets exist in E320, so no wordaccuracy or
semanticconfidence claim. Do not invent oraclewords after seeing results.

Heldout768outputs: for eachworld compute all8full64-output likelihoodproducts.
Correct hierarchical jointprediction is SUM_h posterior_h*PRODUCT_j p_h(y_j),
not product of frozen single-word mixtures. Save correctjointscore, uniform8prior
jointbaseline, trueprofile oracle score (grader only) and separate descriptive
product-of-frozen-marginals forecast clearly labelled. Exactratio gates, binary64
bits descriptive only/no errorcertificate. Given4pairedaliasclasses/uniformprior,
training-informed jointlikelihood/uniformjoint<=4 exactly, hence gain<=2bits over
the entire heldoutdataset, independent of its length. Prediction n64trainedjoint
beats uniform in>=10/12worlds; keep failures and never choose protocols on heldout.

Four gates:all120candidatekernels/all36*15wordmixtures normalize and agree exactly;
allnonempty aliaswordties/posteriorcaps/emptyunique/jointgainbound valid;
Audit correctness canPASS if predictivegateFAIL. Independent math<=300s then
priorhash retention. Checkpoint eachtrainposterior. CPUminutes/under100MB,actualPID
guardphysicalfaultstop/no restart. Notify human before run. No GPU/Azure/native/
protectedtext/sourcelearning/publication/contact/reset or general decipherment.

## Plain-language explanation

**Question.** After finding an observable keypattern, how uncertain are individual
words, and does it predict reserved artificialtext better?

**Approach.** Freeze the learned candidateweights, sum all possible originalwords
and writingpaths, and score reserved outputs without retuning the model.

**Findings.** None yet; exactambiguity and predictivegates are frozen first.

**Limitations.** Equivalent renamed keys still prevent uniqueletterlabels. No
originalwordanswers exist, so this measures probabilities rather than translations.

**Next step.** Use the results to guide broader unknownkey/source controls.
