from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
p=load('data/metadata/E426_preregistration.json');verify_bindings(p['bindings']);x=load('data/metadata/E426_guard_execution_v1.json');verify_bindings(x['bindings']);a=load('results/E426/v1/independent_audit.json');assert a['status']=='pass';check_guard('E426_STANDARD_LOADER');check_guard('E426_FIELD_AUDIT')
report='reports/E426_PRETRAINED_LOADER_WEIGHT_QUALIFICATION_REPORT.md';Path(report).write_text('''# E426 — Standard CPU loader and all stored parameter fields pass

L1/L4 PASS, L2 PASS_EXACT_FIELDS, L3 PASS_PRIVATE_RECORD_HASHES. Standard Kraken6.0.0 loader imports and loads the exact CATMuS1.6.0 model under the explicit CP312.14 overlay path/NumPy2.0.2/Torch2.6.0+cu124/CoreMLtools8.1. CPU only/no requested GPU computation. All8,260private runtime hash bindings and source/model bindings exact. Existing shared prerequisites explicitly read-only; actual-base guard imports overlay packages before shared Torch/base packages. No fully independent-environment claim.

All34state arrays /4,093,916float32parameter values match explicit protobuf fields exactly, with no unrecognized owner/uncovered parameter. Producer and independent auditor assemble convolution, projection and ordinary uni/bidirectional recurrent gates separately; auditor does not call Kraken's loader. Both use the same generated CoreML protobuf implementation, so this is independent field assembly, not independently written binary parsers. Six finite field fixtures pass. Entire loaded state arrays/module/field directories retained.

Input NCHW[1,1,120,0], grayscale modeL, baseline segmentation, recognition model,252output classes. Three bidirectional recurrent stages/200hidden units follow four convolution stages and three width/height pools. Output shape metadata is declared shape arithmetic, not a measured real-line output. Model codec/metadata provenance retained; external training metrics are not our criterion and upstream training overlap stays anticipated/UNKNOWN.

Producer27.94seconds after initial runtime checks/guard41.93seconds; independent audit21.46seconds/physical guards clean. Preserved warnings report missing Apple native proxies/storage libraries, untested CoreMLtools/Torch version combination and a source SyntaxWarning. They did not prevent this exact specification/weight load. Apple-native prediction, model forwards, numerical accuracy, image preparation and recognition remain untested. No monkeypatch/alternative loader/library version change. No new corpus/native/protected/graphic exposure or Azure requirement.

Next separately register synthetic full-network/preprocessing/decoder numerical conformance before any known-TRAIN canary. Successful weight loading is software readiness, not text reading or Voynich decipherment. No native language/key/sounds/meaning established.

## Plain-language explanation

**Question.** Can the established reader load correctly in our local setup?

**Approach.** We loaded its exact file and compared every learned numeric parameter against the stored values, without giving it any manuscript image.

**Findings.** The standard loader worked and every parameter matched. The model expects grayscale lines120pixels high.

**Limitations.** This proves loading, not reading. Some optional Apple components remain unavailable, and the software warns that this Torch combination is not upstream-tested. We have not checked forward calculations or recognized text.

**Next step.** Check synthetic calculations and image preparation, then run a fixed test on the existing known training lines if those checks pass.
''',encoding='utf8')
dump(Path('results/E426/retention_validation.json'),dict(status='pass',predictions=a['predictions'],parameters=34,values=4093916,input=[1,1,120,0],all_field_values_exact=True,shared_protobuf_parser_explicit=True,upstream_warnings_retained=True,no_forward_or_corpus_exposure=True))
bindings=dict(p['bindings']);bindings.update(x['bindings']);note='E426 standardCPUloader:L1/L4PASS/L2exactfieldsPASS/L3privatehashesPASS.34arrays4093916float32values match independentfield assembly, sharedprotobufparser explicit. Input1x1x120xvariable/252classes, upstream warnings retained/clean guards. No forward/images/native/protected values; next synthetic fullnetwork/preprocessing/decoder qualification.'
print(dict(sealed=seal('E426',report,note,['tests/test_E426_parameter_fields.py'],'Source-free standard loader and parameter-field fidelity, no numerical forward/recognition certification',bindings)))
