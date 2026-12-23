from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E517_preregistration.json');f=load('data/metadata/E517_resolution_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E517/v1/independent_runtime_audit.json');core=load('results/E517/v1/independent_core_payload_audit.json');install=load('results/E517/v1/install_status.json');assert a['status']=='pass_pinned_project_runtime' and core['status']=='pass';
for tag in ['E517_PUBLIC_BINARY_RESOLUTION','E517_PINNED_LOCAL_INSTALL','E517_RUNTIME_VERSION_SMOKE_AUDIT','E517_CORE_WHEEL_PAYLOAD_AUDIT']:check_guard(tag)
report='reports/E517_PINNED_TRANSLITERATION_RUNTIME_REPORT.md';Path(report).write_text(f'''# E517 — Pinned conversion runtime installed inside the project

indic-transliteration2.3.82 and thirteen resolved dependencies are installed in envs/E517_indic_transliteration/lib. Public binary-only resolution was frozen before acquisition; all14wheel hashes and installed versions agree. Total wheel bytes:2,378,849. Installation was offline from those exact hashes, with all cache/temp/runtime files inside VoynichAI and no global Python change. The875installed files are fingerprinted; a separate wheel-payload audit checks all{core['core_files_checked']}core conversion-code/scheme-data files byte-for-byte against the preserved package wheel. Raw metadata, requirements, wheels and logs retained.

The documented synthetic phrase idam adbhutam converts to इदम् अद्भुतम् under explicit IAST→DEVANAGARI. This is an operational smoke test, not a proof of lossless conversion, historical phonetics, spelling or a qualified corpus correspondence. Source code shows shortcut application can occur internally; later exact-roundtrip and script-domain gates must detect unsupported or changed strings rather than assume correctness. No auto-detection, scheme customization, lazy nasal/visarga repair or font conversion used.

No natural corpus/control/native text or key scores entered the runtime checks. No model training, GPU/Azure, source-tokenization change, publication or contact. Physical guards clean. A sandbox source-read access denial was resolved by an authorized elevated read; the guard reported no physical storage fault. Software terms/docs are preserved as provenance, not independent language evidence. [Package source](https://github.com/indic-transliteration/indic_transliteration_py), [PyPI project](https://pypi.org/project/indic-transliteration/).

Next register a strict wrapper and independently qualified small alphabet/synthetic examples, requiring literal exact roundtrip and explicit rejection of untouched foreign characters, ambiguous aliases and script/domain mismatches. Only then inspect conversion coverage on the frozen training pilot and known-source candidate domain. Unsupported cases must remain visible; a conversion changes representation, not the source or a Voynich sound value.

## Plain-language explanation

**Question.** Can we prepare a reproducible tool for comparing the writing systems in the known-text control and context sample?

**Approach.** We pinned the software and dependencies, saved their hashes, installed them inside the project and checked a documented artificial example.

**Findings.** The runtime works and its files match the saved package. It has not processed research texts yet.

**Limitations.** A working tool can still change spellings or pass unknown characters through. The smoke test does not guarantee accurate conversion.

**Next step.** Qualify strict roundtrip and rejection rules before using any converted text in a context model.
''',encoding='utf8')
dump(Path('results/E517/retention_validation.json'),dict(status='pass_pinned_project_conversion_runtime',version='2.3.82',distributions=14,wheel_bytes=2378849,installed_files=875,core_payload_files=core['core_files_checked'],no_corpus_or_candidate_conversion=True,not_scientific_correspondence_qualification=True))
paths=[q.as_posix() for q in Path('data/raw/E517_runtime').rglob('*') if q.is_file()];paths+=[s for s in load('results/E517/v1/installed_file_manifest.json')['files']];print(dict(sealed=seal('E517',report,'E517 project-local indic-transliteration2.3.82/14pinnedwheels2378849bytes,875installedfiles/corepayload checked; synthetic smoke only, no corpus/scorer/phonetic adoption.',paths,'Operational pinned project-local runtime, not scientific conversion or linguistic evidence',bindings)))
