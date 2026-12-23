from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E423_preregistration.json');verify_bindings(p['bindings']);a=load('results/E423/v1/independent_audit.json');assert a['status']=='pass';check_guard('E423_COREML_SOURCE');check_guard('E423_COREML_AUDIT')
report='reports/E423_COREML_SOURCE_PORTABILITY_REPORT.md';Path(report).write_text('''# E423 — Source suggests specification access without native prediction; runtime remains untested

C1/C3/C4 PASS, C2 DOCUMENTED_STATIC. Exact1,512,677byte CoreMLtools8.1 source archive matches advertised SHA2564ec92ef1d4b203b1763cf7107edbfab2054ab47ac676ae09b2c5cf5a9af2ad44.706tar entries/9,274,268declared bytes; four of five selected files exist/137,467bytes retained, pyproject.toml MISSING retained. Thirteen reused fixtures pass; independent raw/tar/member/AST audit exact. Producer0.48seconds/clean guards. No installation, build, imports or model parsing.

Pinned [setup.py](../results/E423/v1/source/coremltools-8.1/setup.py) uses setuptools with Python packages and optional shared-library package data; no extension build is declared there. This selected script alone does not prove every build hook/installation path is portable. [models/model.py](../results/E423/v1/source/coremltools-8.1/coremltools/models/model.py) catches unavailable native proxy imports. _get_proxy_and_spec loads the model specification and can return it with no prediction proxy; get_spec/user metadata provide the information Kraken's pinned loader uses. CoreML prediction remains a separate native capability. Package initialization also imports converter/model modules, so transitive imports may still fail. Static evidence makes a normal source-built package a reasonable isolated candidate, not established Windows functionality.

Next separately freeze project-only build/dependency resolution and a CPU runtime. Preserve source archive and build tools/dependency hashes, old environments and failures. Qualify model loading and synthetic numerical/preprocessing behavior before known-TRAIN inference. Do not invent a loader substitute, modify weights or claim external/native prediction. Upstream training overlap remains anticipated/unknown; no fresh generalization or Voynich key/language/meaning. No GPU/Azure need.

## Plain-language explanation

**Question.** Does the missing Windows package prevent access to the reader's model data?

**Approach.** We inspected the dependency's exact source archive, including setup and model-loading code, without running it.

**Findings.** The code appears able to access model data separately from Apple's prediction engine. That gives us a plausible local route.

**Limitations.** We have not built or imported the package, and other imports could still fail. This is a software-readiness finding, not a reading result.

**Next step.** Build and qualify an isolated CPU setup, then test the known training lines only if the checks pass.
''',encoding='utf8')
dump(Path('results/E423/retention_validation.json'),dict(status='pass',predictions={'C1':'PASS','C2':'DOCUMENTED_STATIC','C3':'PASS','C4':'PASS'},static_portability_candidate=True,runtime_untested=True,missing_pyproject_retained=True,no_execution_or_corpus_exposure=True,source_summary_words_upper_bound=180,source_quotes=0))
note='E423 exact CoreMLtools sdist:C1/C3/C4PASS/C2staticdocumented.1512677bytes/digest exact/706tar entries/fourselected137467bytes, missingpyproject retained. Specification-access path can lack nativeprediction proxy statically; build/import/Windows function untested. No execution or corpus exposure/clean guards; next isolated CPUbuild/resolution qualification.'
print(dict(sealed=seal('E423',report,note,[p['asset']['path'],'tests/test_E419_exact_assets.py','tests/test_E421_static_zip.py'],'Exact dependency source portability inspection, not runtime certification',p['bindings'])))
