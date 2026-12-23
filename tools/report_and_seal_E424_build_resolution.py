from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E424_preregistration.json');verify_bindings(p['bindings']);f=load('data/metadata/E424_audit_freeze_v1.json');verify_bindings(f['bindings']);a=load('results/E424/v1/independent_audit.json');s=load('results/E424/v1/producer_summary.json');assert a['status']=='pass';check_guard('E424_BUILD_RESOLUTION');check_guard('E424_BUILD_RESOLUTION_AUDIT')
report='reports/E424_ISOLATED_READER_BUILD_RESOLUTION_REPORT.md';Path(report).write_text('''# E424 — Source build and constrained dependency plan pass; reader not imported

G1 PASS, G2 PASS_PLANNED_GRAPH, G3 PASS_METADATA_AND_FROZEN_BINDINGS, G4 PASS. Exact source built CoreMLtools8.1 into a1,906,378byte py3-none-any wheel, SHA256a674a81e82203cae1ef72caeb2118407c37887ac61ec755abe266b42cee76365. Independent audit compares all603Python wheel members directly to original tar bytes; no native library members. Build artifact is retained, not claimed bit-reproducible across build timestamps/tools.

Private environments/kraken600_cpu_overlay was created with declared read-only Torch/base package paths. It is an isolated overlay sharing prerequisites, not a fully independent environment. Existing environments were never install targets. NumPy2.0.2/Torch2.6.0+cu124/Torchvision0.21.0+cu124 and exact Kraken6.0.0/CoreMLtools8.1 constrained before dry-run. The resolver plans58new artifact versions; independent requirement/marker traversal verifies73dependency nodes/136edges with inherited metadata. All original recorded package versions/declarations match; immutable source/input bindings exact. Entire inherited runtime file content was not freshly rehashed.

Body58.36seconds/guard62.29seconds; audit4.95seconds, physical guards clean. Sampled new files153,188,752bytes after stages (cache/temp/results/privateenv subset), under500MiB planning limit. This sample is not a continuous whole-disk/process measurement. Source setup/build and venv/pip tooling executed; reader/CoreML package import/model load/inference did not. The dry-run also cached binary wheels where metadata resolution required them; no false metadata-only-transfer claim. Exact pip report URLs/versions/digests and logs retained. No new image/text/graphic/native/protected exposure, GPU calls or Azure resources.

Next freeze every planned artifact URL/digest, acquire/check bytes and install only offline into the overlay with ignore-installed/no-deps so inherited packages are not uninstall targets. Then separately register source-free import/model/numerical/preprocessing qualification before known-TRAIN inference. Build/resolution alone is not Windows functionality or recognition. Upstream overlap anticipated/unknown, no fresh generalization or decipherment claim.

## Plain-language explanation

**Question.** Can we prepare the established reader without disturbing the software used for earlier experiments?

**Approach.** We built its dependency from exact source and planned compatible packages in a separate local environment.

**Findings.** The source build worked and the package plan is internally consistent. The original environment's recorded dependencies stayed unchanged.

**Limitations.** We have not installed the reader packages, loaded a model or read a line. Some prerequisites are shared read-only, so this is not a completely independent setup.

**Next step.** Verify and install the exact planned files locally, then run qualification checks before the known training-line test.
''',encoding='utf8')
dump(Path('results/E424/retention_validation.json'),dict(status='pass',predictions=a['predictions'],source_exact_python_members=603,resolved_artifacts=58,dependency_nodes=73,dependency_edges=136,reader_runtime_untested=True,no_model_inference_or_corpus_exposure=True))
bindings=dict(p['bindings']);bindings.update(f['bindings']);extras=['logs/E424_base_runtime_metadata_inventory_v1.json','logs/E424_torch_runtime_metadata_inventory_v1.json','tests/test_E419_exact_assets.py','tests/test_E421_static_zip.py'];note='E424 sourcebuild/planneddependencies:G1/G4PASS/G2plannedgraphPASS/G3metadata+bindingsPASS.603Pythonmembers sourceexact/no native libraries/58resolved artifacts/73nodes136edges. Explicitread-onlyTorch/base overlay/body58.36s/~153MBsampled/clean guards; no readerimport/model/inference. Next exacthash-bound acquisition/offlineinstall then sourcefree qualification.'
print(dict(sealed=seal('E424',report,note,extras,'Isolated source build and dependency resolution; explicitly shared prerequisites, no model functionality certification',bindings)))
