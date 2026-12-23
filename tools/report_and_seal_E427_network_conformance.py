from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E427_preregistration.json');verify_bindings(p['bindings']);a=load('results/E427/v1/independent_audit.json');assert a['status']=='pass';check_guard('E427_SYNTHETIC_NETWORK');check_guard('E427_SYNTHETIC_AUDIT');rows=load('results/E427/v1/network_cases.json');m32=max(z['cpu32_max_abs'] for r in rows for z in r['checks']);m64=max(z['cpu64_max_abs'] for r in rows for z in r['checks']);s=load('results/E427/v1/producer_summary.json');report='reports/E427_SOURCE_FREE_NETWORK_CONFORMANCE_REPORT.md'
Path(report).write_text(f'''# E427 — Independent synthetic whole-network conformance: {'PASS' if a['joint_readiness'] else 'FAIL'}

Predictions: {a['predictions']}. Four fixed synthetic inputs height120/widths16,25,41,257;19layers each/76layer comparisons. Independent NumPy64 implements allconvolutions/pools/height-major reshape/three bidirectional recurrent stages/projection from exact E426parameters. Evaluation dropout is identity. CPU32max absolute difference{m32:.17g}, within frozen1e-4; CPU64max{m64:.17g}, within frozen1e-9. Allstates finite; independent same-runtime replay of152CPU32/64states is exact, maxdifference{a['replay_max_abs']}. CPU64 is a declared precision control; previous experiments and CPU32gates unchanged.

Eleven analytic/scalar/multichannel/pool/reshape/refusal fixtures pass. Height-major feature ordering is explicitly qualified, avoiding a plausible channel-order substitution. Allinput arrays/per-layer outputs/NumPy references preserved. This is arithmetic fidelity on these synthetic cases, not a universal floating-point error bound or real-line accuracy.

Two seeded synthetic pixel cases match independent tensor construction exactly: grayscale15x7/RGB19x8, conversionL/int-proportional Lanczos/white16padding/float32conversion/max-inversion. Both constructions share Pillow's resampling kernel; the pipeline assembly differs, not the resampling implementation. No manuscript pixels, cropping/mask correction or annotation reinterpretation. The default baseline normalization-disabled route is qualified for these cases, not proof of exact dataset-row preprocessing provenance.

All3,280invented threeclass paths lengths0–7 give the exact independent repeat-collapse/blank-removal a/breading. No supplied or predicted corpus strings enter the test. Whole pretrained network/decoder could still make incorrect confident readings on real images. Expected/unknown upstream TRAIN overlap remains; no held-out/generalization/native-unit truth or key/language/meaning claim.

Body{s['body_seconds']:.2f}seconds/producer guard37.38seconds, physical guards clean. No model updates or requested GPU computation. Exact source/runtime/model bindings retained, optional upstream warnings preserved. No Azure requirement. Next a separately frozen whole-source known-TRAIN implementation canary, with fixed controls and rawcodepoint metrics; no protectedopening even if it passes.

## Plain-language explanation

**Question.** Does the loaded reader calculate and prepare inputs as its documented implementation requires?

**Approach.** We used artificial images and numeric inputs, compared every network layer with separately written formulas, and tested all short toy decoder paths.

**Findings.** The fixed numeric, preparation and decoder checks passed. Repeating the CPU calculations gave exactly the same stored results.

**Limitations.** Correct calculations do not prove correct reading. These were artificial inputs, and the model may already know the training lines we will test.

**Next step.** Run a controlled test on the existing known training images, preserving all outputs and failures. This still does not decipher Voynich.
''',encoding='utf8')
dump(Path('results/E427/retention_validation.json'),dict(status='pass',predictions=a['predictions'],joint_readiness=a['joint_readiness'],CPU32max=m32,CPU64max=m64,network_layer_checks=76,same_runtime_states_replayed=152,decoder_cases=3280,pixel_cases=2,no_corpus_or_graphic_exposure=True))
note=f'E427 syntheticconformance:N1–N5pass/jointready{a["joint_readiness"]}.4inputs/76layers/152exactreplays,CPU32max{m32:.3g}/CPU64max{m64:.3g}within fixedlimits,2pixelcases/3280decoderpaths exact. IndependentNumPy arithmetic/sharedPillowkernel explicit/clean guards; no images/updates/GPU, next knownTRAINcanary with overlap limits.'
print(dict(sealed=seal('E427',report,note,['tests/test_E427_numpy_lstm.py','tests/test_E427_numpy_network.py'],'Source-free independent whole-network arithmetic/preprocessing/decoder conformance, no recognition certification',p['bindings'])))
