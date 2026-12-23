from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/E417_preregistration.json');audit=load('data/metadata/E417_audit_freeze_v1.json');verify_bindings(reg['bindings']);verify_bindings(audit['bindings']);g=load('results/E417/v1/independent_geometry_validation.json');a=load('results/E417/v1/independent_numerical_validation.json');assert g['status']==a['status']=='pass'
for tag in ['E417_RESOLUTION_GEOMETRY','E417_RESOLUTION_NUMERICAL','E417_RESOLUTION_GEOMETRY_INDEPENDENT','E417_RESOLUTION_NUMERICAL_INDEPENDENT']:check_guard(tag)
timing=load('results/E417/v1/timing.json');report='reports/E417_HIGHER_RESOLUTION_READER_QUALIFICATION_REPORT.md';text=f'''# E417 — Higher-resolution whole-line reader pipeline qualified before learning

R1–R4 PASS. Same32 already exported nominal TRAIN rawimages/targets/alphabet, full grayscaleBILINEAR resizing toheight64 andwidthcap2048. Existing Reader firstpool(2,2) restores outputT=floor(W/2); no crop/mask/removal of exterior/threshold/deskew. All32 targets now feasible, T169–1003/maxW2007. OriginalE402 statuses retained, includingrow16 originalT103<min110 failure; its newview is a separately declared intervention, not a regrade. E405height32/finerstride1blankfailure unchanged.

Independent systemPython source redecoding verifies everyrawhash/sourcegeometry/derivedpixelsha/uint8view/role/target/formula exactly. No newParquetdecoder, extra source row, nativeimage, protectedvalue ormanualgraphicview. Earlier singleprimedrow2inspection remains the only manualCATMuSview. Higher resolution pluschangedwidthpooling is a joint intervention, not a pure isolated-resolution causal test; blackexterior function/cause stillUNKNOWN.

Seven scientific fixtures pass. Nine source-free fullbackwardchains atheight64/width34,57,83 cover ordinary/repeated/empty targets. CPU64network+CPU64CTC reference, CPU32network+CPU64CTC andGPU32network+CPU64CTC all pass six full loss/logit/input/logit/parametergradient comparisons atunchangedabsolute1e-4. Independent qualified NumPyCTC maximumdelta {a['maximum_NumPy_CTC_difference']}; samehardware replay ofallnine complete chains is exact(maxdelta0). Initialseed/state/input arrays and everygradient retained. This is finite numerical qualification, not recognition or generalization; E403's oldgradientfailure andE404's distinct policy remainpreserved.

Two source-free longshape GPUupdate timings(height64/W2007/T1003/C52) are {timing['steps'][0]['seconds']:.6f}s/{timing['steps'][1]['seconds']:.6f}s, with finite losses/nonzero gradientnorms. Torch allocatedpeak {timing['CUDA_peak_allocated_bytes']}bytes/reserved {timing['CUDA_peak_reserved_bytes']}bytes; wholedevicepeak unmeasured and no futureduration guarantee. SystemCP313.15/PIL andTorchCP312.14/NumPy2.3.5 runtimes remain separate; no CP313ArrowimportintoTorch. Numericalproducer3.39seconds, physicalguards2.94/8.94/2.97/6.98secondsallclean. NoAzure/download/nativeexposure.

Next separately freeze fixed80epochs/paired-mispaired controlled knownscript learning onthese32newviews andunchangedlabels. Botharms sameinitialweights/order/budget/objective/backgroundcontrols; requirepairedCER<=0.60, pairedadvantage>=0.20 andblankbackgroundrefusal, fixedendpoint/protectedclosed. Notifymachine-on duration/storage/checkpoints beforelaunch. Better feasibility/numericalaccuracy alone cannot justify reading or opening protected evaluation.

## Plain-language explanation

**Question.** Can we give the reader more image detail without introducing timing or calculation errors?

**Approach.** We doubled the image height and adjusted horizontal pooling to keep roughly the same number of prediction steps. We checked every derived image and compared calculations on small synthetic examples across CPU and GPU.

**Findings.** All32 known-text lines fit the timing requirements. The numerical checks passed and replayed exactly. The larger images are ready for a controlled learning test.

**Limitations.** We have not shown that this reader can recognize medieval writing. Several pipeline choices changed together, and the effect of the dark exterior remains uncertain. These are known-script controls, not Voynich translations.

**Next step.** Train identical readers with correct versus deliberately incorrect image-label pairings. Compare their fixed final performance and blank-image behavior before trusting the visual model.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/E417/retention_validation.json'),dict(status='pass',all32_fullviews_and_rawsourcehashes_exact=True,all32_targets_feasible=True,nine_synthetic_chains_exact_replay=True,predictions=a['predictions'],oldfailures_and_protected_boundaries_preserved=True,no_reading_success_claim=True));bindings=dict(reg['bindings']);bindings.update(audit['bindings']);bindings['data/metadata/E417_audit_freeze_v1.json']=sha('data/metadata/E417_audit_freeze_v1.json');note='E417 resolutionqualification:R1–R4PASS/32H64fullviews allfeasible/T169–1003/7fixtures/9syntheticchains/sixfixed1e-4comparisons. Rawpixels/targets/rolesandfullgradientreplayexact, no recognition/protected/nativeclaim/clean guards. Jointresolution-poolingintervention; next fixedcontrolledknownscriptGPUlearning with advance notice.';print(dict(status='sealed',paths=seal('E417',report,note,['tests/test_E417_resolution_reader.py'],'Height64 whole-image geometry and source-free mixed CPU64-loss numerical qualification',bindings)))
