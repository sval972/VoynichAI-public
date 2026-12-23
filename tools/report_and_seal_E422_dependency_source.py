from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E422_preregistration.json');verify_bindings(p['bindings']);a=load('results/E422/v1/independent_audit.json');assert a['status']=='pass';check_guard('E422_DEPENDENCY_SOURCE');check_guard('E422_DEPENDENCY_AUDIT')
m=load('results/E422/v1/coremltools_selected_metadata.json');assert m['version']=='8.1';assert len(m['release_artifacts'])==18 and not any('win' in z['filename'] for z in m['release_artifacts']);sd=[z for z in m['release_artifacts'] if z['packagetype']=='sdist'];assert len(sd)==1
report='reports/E422_PINNED_PREPROCESSING_DEPENDENCY_REPORT.md';Path(report).write_text('''# E422 — Pinned preprocessing resolved statically; no Windows wheel for candidate dependency

D1/D4 PASS, D2 DOCUMENTED_STATIC, D3 DOCUMENTED_METADATA. All66selected Python/license/author members (761,274bytes) exact; independent ZIP/AST checks pass. The full raw wheel remains preserved; bundled model/image bodies excluded. One pinned JSON request200, exact response hash retained. Body1.47seconds/clean guards. No imports, installation, model parsing or inference.

Exact [dataset/utils.py](../results/E422/v1/source/kraken/lib/dataset/utils.py) defines ImageInputTransforms. It converts channels, selects center normalization when valid_norm allows it, otherwise resizes, adds white padding, converts to tensor and inverts intensity. [functional_im_transforms.py](../results/E422/v1/source/kraken/lib/functional_im_transforms.py) implements proportional integer-width Lanczos resizing and tensor inversion as max-minus-input. [rpred.py](../results/E422/v1/source/kraken/rpred.py) disables center normalization for baseline-derived lines. These code relationships are documented; the acquired model's actual geometry/metadata and selected-row extraction provenance are still unparsed/unknown. Do not infer a justified pixel correction or exact row-to-model binding.

[models.py](../results/E422/v1/source/kraken/lib/models.py) wraps the loaded network with evaluation mode, softmax, CTC decoding and codec conversion. Actual output-weight/preprocessing equivalence remains untested. Importing the dataset package also imports training dataset modules; static dependency closure does not guarantee minimal runtime availability.

The exact [CoreMLtools8.1 metadata](https://pypi.org/pypi/coremltools/8.1/json) lists17macOS/Linux wheels and one1,512,677byte source archive, no Windows wheel. This is pinned-release availability, not proof that source installation or protobuf use is impossible on Windows. Source archive exists but was not acquired or executed here. Existing NumPy conflict/qualified environments are unchanged; no platform support/functionality claim.

Next inspect the exact advertised source archive's setup/model wrapper statically, before deciding between a standard private install and a separately qualified portable route. Preserve source licenses and version hashes. Known-reader inference would be a TRAIN-only implementation canary with anticipated/unknown upstream overlap, not fresh generalization or Voynich reading. No GPU/Azure required.

## Plain-language explanation

**Question.** How does the established reader prepare a line, and can its dependency be installed here?

**Approach.** We inspected exact source files and the dependency's published file list without running either program.

**Findings.** We now have the image preparation rules. The chosen dependency release supplies no ready-made Windows package, but it does supply source code.

**Limitations.** We have not proved that source installation works, loaded the model, or read these lines. The original line preparation is still not fully tied to a documented version.

**Next step.** Inspect the dependency's source and qualify an isolated local setup before inference.
''',encoding='utf8')
dump(Path('results/E422/retention_validation.json'),dict(status='pass',predictions={'D1':'PASS','D2':'DOCUMENTED_STATIC','D3':'DOCUMENTED_METADATA','D4':'PASS'},source_members=66,source_bytes=761274,metadata_artifacts=18,Windows_wheel_available=False,source_archive_available=True,no_execution_or_reading_claim=True,external_metadata_summary_words_upper_bound=80,external_quotes=0))
note='E422 pinned preprocessing/dependency:D1/D4PASS/D2staticdocumented/D3metadata documented.66source/license members/761274bytes exact; CoreMLtools8.1has17macOS/Linux wheels+sdist/noWindowswheel. Normalization/resize/inversion code documented, actualmodel/rowbinding and runtime stillunknown. No execution or corpus exposure/clean guards; next exactdependency-source inspection.'
print(dict(sealed=seal('E422',report,note,['tests/test_E421_static_zip.py'],'Pinned preprocessing source and candidate dependency platform metadata; no functionality claim',p['bindings'])))
