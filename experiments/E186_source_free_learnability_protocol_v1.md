# E186 — Source-free image-reader learnability, fixed four arms

## Question and scope

E177 failed on the qualified practice corpus. Before more historical reader training, can the unchanged local/recurrent architectures learn simple invented symbols whose answers are certain? This adaptive diagnostic cannot establish historical label fidelity, language, phonetic mapping, decipherment or universal architecture quality. No native/global corpus, new sources, FIT historical images, CAL/FINAL/validation/test/unselected/author-test are read. Labels2,3,4,5 are opaque IDs, never decoded as Hebrew/Unicode.

## Frozen data and arms

Generate idealized 32pixel-high strip images: each of four symbols fills its own8pixel-high vertical band with grayscale95 on white255. Right-to-left physical raster is reversed by the unchanged coarse feature extractor into reading order. Original41features (five offsets of eight4pixel bands plusbias) are used. Wide geometry: three frames per symbol and one blank after each. Variable geometry: 1+(label+position)%4 frames and a separator only between repeated adjacent symbols. Blank frames start/end all rows.

FIT24 wide rows comprise four singles, all16ordered pairs and four rotations of(2,3,4,5),52reference labels. PROBE64wide/64variable rows comprise all ordered triples,192labels per set, disjoint full target sequences fromFIT (substrings/shared symbols are intentional). Blank controls use every generated width; white and clippedGaussian amplitude8 with seed186100+width, known empty by construction. Source-free probes measure compositional/geometry transfer, not historical generalization.

Four arms: ordinary BiRNN D41H24/4688parameters and local tanh MLP D41H64/4704parameters, each with Adam rate.01 and.001. Initialization seed177003 shared within architecture, original32outputs retained. Architecture/random draw differences prevent a pure isolated recurrence claim. Objective: realCTCloss/targetlength, empty4*CTCloss/framecount. Adam beta.9/.999 epsilon1e-8, globalnormclip5. New FixedRateAdam .01 is bit-identical to oldJointAdam in fixtures.

300 rounds fixed, each visiting all24FITrows in permutation default_rng(186003+round). For each row train real then matched-width white empty, each arm in order recurrent_010,recurrent_001,local_010,local_001:48updates/round/arm;14,400/arm;57,600total. No training on probes/noise. Save generatedrasters/features/targets, every update loss/norm, roundorders, full parameters/moments/steps at0/every20/300. Endpoint300only; progress does not select a checkpoint. No early-success stopping or adaptive rate changes.

## Registered diagnostic predictions and verification

Prediction: at least one fixed arm simultaneously has FIT24/24greedyexact, wide-probe CER<=.05, and all white controls greedyempty. Report every arm/predicate even on failure. Variable geometry/noise are fixed secondary stress descriptions, never a selection gate or evidence of historical readiness. No selected-language beam/language model; greedy only avoids hiding basic failures behind a decoder.

31scientific fixtures before registration: fixedAdam5/symbol6/recurrent12/numericalaudit5/contract3. Independent verifier separately reconstructs every raster and scalar feature (absolute2e-16), checks allroundorders/57,600objectives/norms/updates/all16checkpoints bit-exact with independently written derivative/Adam formulas; shared low-level CTCgradients are explicitly not independent derivatives and already source-free-qualified. Separately explicit CTCgraph sums audit all endpoint reference/selected probabilities (absolute1e-10), greedy/editmetrics and predicates. Initializations use existing frozen seedconstructor, not a second RNG algorithm. Preserve failures before any amendment.

## Execution

LocalCPU estimate5–25minutes including replay/priorhashes, under150MB and2GBRAM. Save every20rounds; nativeverified immutable checkpoints. Storageguard every20sec stops on new disk154/NTFS140; preserve partial outputs, no restart overwrite. No GPU/Azure needed for small matrices. Notify user before launch. Freeze code/input hashes and localcommit before results. Report with plain-language question/approach/findings/limits/next. Continue activegoal toaround5%remaining after completion; no publication/contact/reset redemption.
