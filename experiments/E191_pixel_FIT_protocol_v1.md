_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E191 — Frozen historical FIT coarse/pixel reader comparison

## Question and exposure contract

Following E190's source-free geometry result and registered version2 exact replay, can fresh local coarse and pixel readers learn correspondence on four existing historical known-script FIT sources? Reuse all176 unchanged E170/E172-qualified lines:92original plus84added literal-punctuation rows. Four existing JPEG/XML sources, boxes, masks, source roles, labels and32classes remain unchanged. The 528 views are explicitly176×3. No CAL/FINAL/unselected/author-test/native/validation/test content is acquired, fitted, evaluated or used for choice. This is adaptive practice, not unseen-source recognition, Hebrew identification or Voynich decipherment. Preserve E172/E174/E177 negative results.

## Views, architecture and training


Four arms in order paired_coarse,mispaired_coarse,paired_pixel,mispaired_pixel. Coarse41→105tanh→32,7697parameters; pixel1→8→16→16convolutions/tanh/128→32head,7696parameters, unchanged E190 architectures. Seed191003, paired/mispaired arms share exact architecture-specific initial parameters; no pretrained weights, recurrence or language model. Frozen E172 cyclic mismatches are retained and explicitly feasible in every geometry. Wrong labels come from a distinct line within the same FIT source; endpoint scoring always uses the actual unchanged line label.

BalancedCycles seed191003, eight draws/source/round, four sources,600fixedrounds. Oddrounds original; round2mod4 shrink; round0mod4 expand. Each occurrence updates allfourarms on real then same-length generatedemptyimages. Empty_recipe/empty_raster unchanged: alternatingwhite and fixedbackground families/amplitudes/noise seeds; preserve19200recipes/raster hashes. GPUfloat32 forward/backprop, CPUdoubleCTC with explicit feasibility andzero_infinity=False. FixedAdam.001,beta.9/.999,epsilon1e-8,foreach/fused/amsgradfalse,globaldouble gradientnorm clip5, emptycoefficient4. Deterministic settings/oneCPUthread/TF32off unchanged.64updates/arm/round,38400/arm,153600total. Save every update,600samplingorders/geometrychoices/counts, fullparameters/Adamstate at0/every20/600 (31states). Fixed600endpoint only, no earlysuccess or checkpointselection.

Training operationalcap3600seconds checked aftercompletedround; checkpoint and labelincomplete if not600, no endpoint inference/performanceclaim. Evaluationcap3600seconds aftercompletedoutput retainspartialoutputs/incompleteflag without predicates if2048notdone. No overwrite/silentresume. Storageguard polls20seconds and stops on newdisk154/NTFS140.

## Evaluation and predictions

Evaluate original176FITviews plus80generatedbackgrounds already defined in E172 (64fixedgrid/16prospective-to-E172, nowreused). No natural-paper blank denominator is claimed. Fourarms×twofixeddecoders(greedy,beam32)×256rows=2048outputs and1024savedemissionmatrices. Save target/selected CTCprobabilities, every beam's32hypothesis lowerbounds, truecodepoints/opaqueclassIDs, errors, exactness, all48source/background metrics,64original/addedsubsetmetrics,8equal-source macros and8backgroundtotals. Score mispaired arms against correct original labels, not their training donors.

Primary correspondence: BOTHpairedbeam arms have strictlylowerCER thanownmispaired arm in EACHsource. Separate sourcefit: BOTHpairedbeam arms<=50%CER in EACHsource. Strictgeneratedbackground refusal: zero nonempty paired outputs for bothdecoders acrossall80cases. Jointprediction requiresallthree. Reportallconjuncts/arms evenifgatefails. No selectedwinner or CALfit. Compare prior E172 macroresults descriptively with all changes acknowledged (architecture, initialization, rate/backend and widthcoverage), not an isolatedpixelcausalestimate. No soundmapping/translation claim.

## Scientific verification

45fixtures: priorE19031 plus10viewpreparation and4longsequence/canonical-layout tests. CPUfiniteobjective and GPUmodule/functionalupdates on21/141/169frame inventedinputs pass beforeFITlearning. Independent verifier reads rawJPEG/XML and existingmasks/contracts, literalDOMstrings, directmaskedresize/read-order/oddpadding, scalar41features andexplicitviewwidths. Reconstruct all528views, original176E172features,targets/donors/subsets/rolecounts andtensorCstrides before replay. Preserve mask/source provenance; this doesnotindependentlycertify physicalglyphlabels.

Generate samplingstreams directly from frozenRNG rules ratherthanproductionBalancedCycles. Independentlygenerate19200emptyrasters/recipes and compare hashes, source/emptyF32tensors, all153600loss/norm/step records and31fullstates bitexact via separatefunctionalTorchgraph/update orchestration. SharedTorchprimitives/Adam/seedconstructor remain explicit; priorNumPy/finite-difference fixtures supply separatearithmetic evidence. All1024endpointemissions matchbitexact. Recompute2048greedy/beamoutputs,4096explicitgraphprobabilities within1e-8, allbeam lowerbounds within1e-8, allmetrics/macros/subsets/predicates. Beamrecursion is the alreadyqualifiedsharedimplementation, with independentprobabilitybounds, not asecondindependentbeamdecoder. Checkallpriorsealedfiles/rawwheels. Preserveanyfailedgatebeforeanexplicitversionedamendment.

## Resources and reporting

169-frame source-free measured perstepcoarse.00504s/pixel.00705s estimates training929seconds/replay1857secondscombined; mixed real/emptylengths differ, so this is operationalplanning only. Advanceuserestimate40–60minutes includingdecoding/checks; under100MBnewartifacts and2GBallocatedGPU/RAM (contextadditional),31checkpoints. NoAzure/sourcepurchase/contact/publication/reset. Freeze inputs/code/protocol and localcommit beforelearning. Newreportincludesplain-languagequestion,approach,findings,limits,nextstep. Continueauthorizedresearchtowardabout5%allowanceremaining aftercompletion.

