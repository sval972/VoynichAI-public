from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,verify_bindings,check_guard
p=load('data/metadata/E432_preregistration.json');x=load('data/metadata/E432_extracted_binding_v1.json');f=load('data/metadata/E432_completed_producer_binding_v1.json');bindings={**p['bindings'],**x['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E432/prediction_v1/independent_audit.json');b=load('results/E432/source_v1/independent_source_audit.json');assert a['status']==b['status']=='pass' and a['joint_readiness'];[check_guard(t) for t in ['E432_VAL_EXTRACTION','E432_VAL_SOURCE_AUDIT','E432_VAL_READER','E432_VAL_READER_AUDIT']];rows=load('results/E432/prediction_v1/case_manifest.json');src=[r for r in rows if r['kind']=='source'];assert len(src)==5 and all(r['target_timing']['literal']['status']=='FEASIBLE' for r in src);report='reports/E432_FROZEN_LOCAL_VALIDATION_READER_REPORT.md'
Path(report).write_text('''# E432 — Frozen locally heldout known-script canary passes

V1–V4 PASS; V5 PASS_EXACT_REPLAY_AND_METRICS; joint local validation canary TRUE. Allfive metadata-defined E401VAL rows selected before value exposure, under a preregistered fixed evaluation. Unchanged E428baseline reader/preprocessing/weights/strictcodec/greedy, no width search or selection from validation performance. Failed E430intervention remains preserved. No language, key or Voynich decipherment.

| Fixed comparison | Literal errors /target codepoints | CER | Exact lines | Validempty outputs |
| --- | ---: | ---: | ---: | ---: |
| FiveVALsource images, pairedlabels |45 /892|5.0448%|0/5|0/5|
| Sameoutputs, fixedoffset1mismatchedlabels |803 /892|90.0224%|0/5|0/5|
| Fivewhitewhole-frame controls |0 /0|notdefined|5/5|5/5|
| Fivelower-median controls |0 /0|notdefined|5/5|5/5|

The84.9776percentage-point paired/mismatched gap exceeds the frozen40point criterion, primaryCER below20% and0unreadable. NFDsecondary45/892equalsliteral; no normalizationreplacesprimary. Allfive targets strictencodable/timingFEASIBLE; no filtering. Per-line literalerrors:row1 17/151;row22 15/114;row23 5/105;row52 4/263;row53 4/259. These add exactly45/892. No perfect source line and no sourceemptydecode.

## Frozen evaluation and exposure boundary

Protocol/code/auditor/sourcehash/roleledger/thresholds and allfiveindices[1,22,23,52,53] frozen before any researchmaterialization of their text/images. ProducerArrowdecodes80mixedcodecslots internally, then takes onlyfiveVALrows beforeto_pylist. Independent sourceauditor repeats80internal/fiveVALmaterializations:aggregate160internal slots/10materializations/fiveuniqueVALrows. FINAL0/TRAIN0newresearchrows,0manualviews,0nativeexposure. No claim of pristine protectedinternal bytes. Exactsourcebytes/literalstrings/CPsequences/geometry matchindependently; raw versions and roleledger unchanged.

These5VALrows are now exposed evaluation evidence, not pristine futurevalidation. They did not enter featuredesign/alphabet fitting/modeltraining or geometry/decoder choice; future work must not tune to their results. FINALfiveknownscript rows remainclosed, native47TRAIN/28VAL/26FINAL boundaries unchanged exceptoldE128. All32oldknownTRAIN rows are still the exploration set. Extractionbinding before sourceaudit/inference and completedpredictorbinding before replay retained.

Locallyheldout does not imply previously unseen by the publicpretrainedmodel. Upstreamtrainingoverlap is anticipated/UNKNOWN, same datasetfamily andshelfmark; page/writerindependenceUNKNOWN. This is a local evaluation/implementation canary, not independent generalization, certified annotation/physicalglyph truth or a transferable unknown-script reader. Better pooledCER thanTRAIN is descriptive; unequal smallsets are not evidence of improved learning or a statistically tested transfer advantage.

Independent predictor audit reconstructsall15pixels/tensors, replaysall15probabilityarrays exactly(maxdifference0), checksstrictgreedy paths/literalNFDtiming/role identities and recomputesmetrics with separate2DDP. All34modelarrays unchanged. SharedPillow/codec explicit. Twelvefixtures pass, sixselectionfixtures additionally logged at extraction. Producer36.22seconds/guard49.94seconds/7,324,751bytes, predictor auditguard35.44seconds; extraction/sourceauditguards2.98/2.92seconds. Allphysicalguards clean, optionalCoreMLwarnings preserved. Zero modelupdates/GPUrequests/newdownloads/Azure/contact/publication/reset.

Observation: the fixedreader extracts substantial matching text from the five locallyunexposed validation images andrefuses allfixedbackgrounds. Inference: the known-script pipeline has passed both fixedlocalTRAIN andfrozenlocalVALcanaries, while larger transfer andphysicalunit boundaries remainunresolved. Next seek source-backed coordinate/annotation availability andexplicit image-to-transcription constraints forTRAIN-only nativework; do not keep modifying this model to improve theseVALscores or inferlettervalues from Latin output.

## Plain-language explanation

**Question.** Can the unchanged reader handle the five known-script validation examples we had kept out of our local research?

**Approach.** Before opening them, we froze the exact images, reader settings and passing criteria. We then compared its readings with the labels, tested blank copies, and checked deliberately mismatched answers.

**Findings.** The reader made45errors across892targetcharacters, about5errors per100. Wrongly paired answers scored much worse, and allblank copies returned nothing. Repeating the calculations gave exactly the same results.

**Limitations.** None of the five lines was perfect. The public model may already have seen these pages, and five related examples cannot establish broad accuracy. This does not identify Voynich letters or translate its text.

**Next step.** Keep these examples as completed evaluation evidence and preserve the remaining final-test boundary. Seek reliable image-to-writing coordinates and physical constraints before using the visual pipeline to investigate native units.

[Protocol](../experiments/E432_FROZEN_LOCAL_VALIDATION_READER_PROTOCOL.md), [exposurelog](../results/E432/source_v1/exposure_log.json), [sourceaudit](../results/E432/source_v1/independent_source_audit.json), [predictoraudit](../results/E432/prediction_v1/independent_audit.json).
''',encoding='utf8')
dump(Path('results/E432/retention_validation.json'),dict(status='pass',predictions=a['predictions'],joint_local_validation_canary=True,source_errors=45,source_codepoints=892,source_CER=45/892,mismatched_errors=803,background_empty=10,exact_source_lines=0,all5_timing_feasible=True,unique_VAL_rows_exposed=[1,22,23,52,53],FINAL_new_research_exposure=0,native_new_exposure=0,no_VAL_tuning_or_fresh_upstream_generalization_claim=True,upstream_overlap_unknown_anticipated=True))
note='E432 frozenevaluation localVALall5:V1–V5PASS/45of892literalerrors5.0448%/mismatch90.0224%/10backgroundsempty/15exactreplays/0perfectlines/all5timingfeasible. RegisteredbeforeVALvalues;160internalArrow slots/10materializations/5uniqueVALnowexposed,0FINAL/native/VALfeaturetuning. UpstreamoverlapanticipatedUNKNOWN/notfreshgeneralization. Next source-backedcoordinate/annotationavailability andphysicalunit constraints, retainTRAINexploration/FINALclosure.'
print(dict(sealed=seal('E432',report,note,['tests/test_E432_validation_selection.py'],'Documented frozen local validation canary, exact exposure boundary and upstream-overlap limitation',bindings)))
