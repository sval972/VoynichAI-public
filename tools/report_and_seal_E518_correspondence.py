from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E518_preregistration.json');f=load('data/metadata/E518_output_binding_v1.json');bindings={**p['bindings'],**f['bindings'],**p['runtime_bindings']};verify_bindings(bindings);s=load('results/E518/v1/summary.json');a=load('results/E518/v1/independent_recursive_codec_audit.json');assert a['status']=='pass';check_guard('E518_STRICT_SCRIPT_QUALIFICATION');check_guard('E518_CODEC_RECURSIVE_AUDIT');report='reports/E518_LITERAL_SCRIPT_CORRESPONDENCE_REPORT.md'
Path(report).write_text(f'''# E518 — A partial literal script codec qualifies with explicit refusals

Twenty-two fixtures pass. The fixed finite alphabet generates {s['roman_unique_inputs']} unique Roman inputs and {s['cases']} direction-specific cases: {s['accepted']} accepted literal roundtrips and {s['refused']} refused cases. All outcomes retained. Independent suffix-recursive inventory matching and forward/reverse checks reproduce every acceptance/refusal; the pinned conversion library is shared, so this is not independent phonetic or historical confirmation.

The wrapper requires complete input and output coverage by the selected scheme inventory and exact codepoint-for-codepoint reverse equality. Unknown characters, mixed scripts, ordinary spaces/digits/danda/markup and overlong/empty inputs are refused rather than passed through or glued. Recognized aliases still fail if the library changes their literal spelling, such as uppercase A returning lowercase a. Attempts and reasons retained. No normalization, spelling repair, automatic language detection or scheme customization.

Accepted strings need not be grammatical words. This is an explicitly partial representation tool, not language recognition, phonetic truth, original orthography or a Voynich sound assignment. Consonants/inherent vowels and multi-codepoint inventory strings are processed by the pinned library; roundtrip verifies string consistency only. Noninjective library aliases and unsupported source forms remain outside the admitted domain. No natural corpus/control/native text converted or scored during qualification.

All software hashes remain unchanged; source/protected splits and old results intact. Storage guards clean. Next prospectively measure correspondence coverage on the fixed TRAIN pilot and the known reference candidate domain, preserving refusals/gaps and checking source representation parity before any context ranking. A probability model and its baseline/refusal controls must be frozen separately.

## Plain-language explanation

**Question.** Can the conversion tool change writing systems without quietly changing or ignoring a string?

**Approach.** We required supported symbols on both sides and an exact conversion back to the original. We tested small complete combinations and deliberately unsupported inputs.

**Findings.** Some conversions work exactly; others are rejected with their attempted output preserved. The checks agree across two matching algorithms.

**Limitations.** An exact roundtrip does not make a string grammatical or reveal any manuscript sounds. The tool supports only a declared subset.

**Next step.** Check coverage and source differences on the fixed research texts before fitting or comparing context scores.
''',encoding='utf8')
dump(Path('results/E518/retention_validation.json'),dict(status='pass_partial_literal_script_codec',fixtures=22,cases=s['cases'],accepted=s['accepted'],refused=s['refused'],no_natural_inputs_or_scores=True,not_phonetics_or_language_certification=True))
# Runtime files are freshly checked inputs, not newly staged environment paths.
print(dict(sealed=seal('E518',report,f"E518 partialscriptcodec passes22fixtures/{s['cases']}finitecases, {s['accepted']}exactroundtrips/{s['refused']}refusals independently checked; no naturaltext/scorer/soundvalues.",['src/corpus/strict_script_correspondence.py','tests/test_strict_script_correspondence.py'],'Source-free qualification of partial literal scheme correspondence, not language identification',bindings)))
