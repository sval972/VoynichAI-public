from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
reg=load('data/metadata/LR048_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/LR048_text_metadata_freeze_v1.json')['bindings']);a=load('results/LR048/v1/independent_validation.json');assert a['status']=='pass'
for tag in ['LR048_PRIMARY_TEXT_METADATA','LR048_PRIMARY_READINESS_INDEPENDENT']:check_guard(tag)
report='reports/LR048_PRETRAINED_KNOWN_READER_READINESS_REPORT.md';text='''# LR048 — Public known-reader weights identified; current runtime is not a ready installation target

R1 DOCUMENTED_METADATA_READY_FOR_ACQUISITION, R2 PARTIAL_DOCUMENTARY, R3 NOT_READY_IN_EXISTING_ENVIRONMENT, R4 SEPARATE_ACQUISITION_AND_RUNTIME_QUALIFICATION_ONLY. This is source/runtime readiness, not a model success or a Voynich reading.

The [selected author record](https://zenodo.org/records/15030337) identifies CATMuS Medieval1.6.0, NFD/graphemic training and the recognition dataset. Its [exact JSON metadata](https://zenodo.org/api/records/15030337) declares CC-BY4.0 and catmus-medieval-1.6.0.mlmodel:16,388,487bytes, MD5 326a6ea675661ec9ce0bb6b1958de495. The [Kraken6.0.0 package metadata](https://pypi.org/pypi/kraken/6.0.0/json) declares Python>=3.9/<3.13, Torch>=2.4/<2.8, NumPy~=2.0.0 andCoreMLtools~=8.1. Its universalwheel is4,974,482bytes withadvertisedSHA2565aea2523c3e3a351861854151a90123bd17be6225b9b6401568e9de29206ae15.

Our existingTorchCP312.14/Torch2.6 satisfy those two declared numeric ranges, while itsNumPy2.3.5 conflicts withthat package requirement. Preserve the qualified environment; do not downgrade it. Package metadata alone doesnot certify Windows operation, dependency binary availability, model loading or exactinput preparation. Those remain unverified. Newer/redirected documentation and two internal-error routes are preserved; the versionedJSON facts do not depend on those pages. No source-version fallback, weight conversion or code implementation consulted/assumed.

Exact upstream training manifest and overlap withour32 knownTRAIN lines are UNKNOWN and anticipated; the record references the same dataset family. A future canary is source/implementation evidence, not fresh generalization, heldout evaluation, semantic truth ornativeglyph identity. Neither previously obtained protectedvalues nor newones are opened. Public metadata/advertisedchecksum is not an acquired modelSHA256; that staysUNKNOWN until separately frozen acquisition validates bytes. Legacyformat portability/requiredsoftware still need an isolated qualification.

Threequeries/fourwebopens/threefinds/twoordinarymetadataGETs, bothGETs200/exactbodySHA256retained;0weight/packagebinarydownloads/installs/inference/graphicviews. Receipt audit verifies exactproperties/counts/rawhashes, notautomatic historical/semantictruth. Publishedsample/API/externalmetric snippets are documentary exposure, notourpilotreadingtruth orcriterion. Guards12.94s/2.99s clean. Existing sources/splits/rawlabels/models/runtimes remain unchanged; noAzure/contact/signup/reset/publication.

Next separatelyregister acquisition ofthese exactpublicweight/package-source bytes withchecksum/size/noexecution caps. Then inspect source/runtime requirements and qualify a private Windows-compatible reader path before any knownTRAIN image inference. If normalcompatibility fails, preserve it and explicitly register any portable alternative; do not silently modify existing scientific software or declare officialWindows support.

## Plain-language explanation

**Question.** Can an established reader help us diagnose why our small reader outputs nothing?

**Approach.** We checked a specific public model's provenance and software requirements before downloading or running it.

**Findings.** A clearly identified model is available, but our current environment is not ready to install its required software unchanged.

**Limitations.** It may already have trained on the known pages we would test, so success would not show new-text generalization. It would not decode Voynich or establish its units. Compatibility and actual model behavior remain untested.

**Next step.** Acquire and verify the exact files, then qualify an isolated setup. Test only already allowed knownTRAIN material with overlap and uncertainty explicit.
''';Path(report).write_text(text,encoding='utf8');dump(Path('results/LR048/retention_validation.json'),dict(status='pass',predictions=a['predictions'],model_record_id=15030337,model_version='1.6.0',model_binary_sha256_unknown=True,existing_numpy_mismatch=True,Windows_and_exact_training_overlap_unknown=True,all_source_derived_summary_words_conservative_upper_bound=175,source_quotes=0,no_download_install_inference_or_native_protected_evaluation=True));bindings=dict(reg['bindings']);bindings.update(load('data/metadata/LR048_text_metadata_freeze_v1.json')['bindings']);bindings.update({p.as_posix():sha(p) for p in Path('literature/raw').glob('LR048_web_call*.json')});bindings.update({p.as_posix():sha(p) for p in Path('literature/raw/LR048_metadata').rglob('*') if p.is_file()});note='LR048 knownreaderreadiness:exactCATMuS1.6.0public16,388,487bytes/MD5/CCBY4 andKraken6.0.0wheel/sourceconstraints documented. ExistingNumPy2.3.5mismatch/WindowsandtrainingoverlapUNKNOWN;3queries/4opens/3finds/2metadataGETs200/0binaryinstallinference/clean guards. Next exactacquisition thenisolatedruntimequalification, no native/generalizationclaim.';extras=['literature/notes/LR048_pretrained_known_reader_readiness_scope.md']+[p.as_posix() for p in Path('literature/raw').glob('LR048_web_call*.json')]+[p.as_posix() for p in Path('literature/raw/LR048_metadata').rglob('*') if p.is_file()];print(dict(status='sealed',paths=seal('LR048',report,note,extras,'Primary exact known-reader weight/package metadata and isolated runtime readiness, training-overlap uncertainty',bindings)))
