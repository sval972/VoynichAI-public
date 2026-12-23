from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E519_preregistration.json');f=load('data/metadata/E519_output_binding_v1.json');bindings={**p['bindings'],**f['bindings'],**p['runtime_bindings']};verify_bindings(bindings)
s=load('results/E519/v1/summary.json');a=load('results/E519/v1/independent_natural_coverage_audit.json');assert a['status']=='pass' and a['scalar_occurrences_checked']==3087
check_guard('E519_NATURAL_SCRIPT_COVERAGE');check_guard('E519_NATURAL_SCRIPT_AUDIT')
report='reports/E519_NATURAL_SCRIPT_COVERAGE_AND_PARITY_REPORT.md'
assert not Path(report).exists()
Path(report).write_text('''# E519 — Natural text mostly roundtrips; representation parity remains unresolved

The fixed external TRAIN pilot contains 522 segments and 2,614 FORM token occurrences (1,903 distinct strings). The unchanged partial conversion accepts 2,608 occurrences. Every word converts exactly in 517 segments; five segments remain refused as complete contexts. No partial context is stitched into a replacement sentence.

One `om` occurrence fails exact reverse equality. Five occurrences contain U+FFB1 in `puroﾱāśam`, `puroﾱāśaḥ` or `kﾱptiḥ`, outside the admitted repertoire. These literal source spellings and attempted conversion results remain preserved. They are not automatically repaired or evidence against Sanskrit. Five repeated failures are not five independent source defects.

Of the 473 unchanged known-control dictionary values, 472 roundtrip from Devanagari. The only refusal is the literal Latin string `missing`, traced in E513 to four `[missing?]` source lines. It must remain an uncertainty boundary, not an ordinary Sanskrit word. The external scalar check is also not a language detector: a supported Roman string can roundtrip without being Sanskrit.

The already-decoded REFERENCE_TRAIN source has 87 literal ASCII colons, all immediately following a Devanagari-block character, and zero U+0903 visarga characters. This is an observation about codepoints. The source's intended punctuation convention is not certified. The old letter-run view omits the colons, while the external view can retain visarga. No colon substitution, old tokenization change, source repair or source-language inference has been made. Representation parity is explicitly UNESTABLISHED.

The independent suffix-recursive inventory matcher and the pinned library primitive reproduce all 3,087 scalar occurrence decisions and the segment renderings; literal punctuation counts agree. The shared conversion library limits independence. Twenty-two qualification fixtures pass. Both storage guards are clean. No model training, candidate scores, protected text, native pixels or manuscript interpretations were added.

Next qualify a small probabilistic scorer with explicit boundaries and baseline controls. Audit source overlap before fitting. A result on these texts must acknowledge orthographic mismatch, source age/domain and uncertainty; an independent known-language control with an exact declared representation is preferable to silently correcting the older control.

## Plain-language explanation

**Question.** Can we compare the external training text with possible readings without the conversion tool changing them?

**Approach.** We checked every word, required an exact conversion back, and kept a whole sentence out when any word failed. We also inspected the older control's punctuation without changing it.

**Findings.** Almost all external sentences convert exactly. A few unsupported spellings remain visible. The older control has a punctuation convention that does not directly match the external corpus.

**Limitations.** Reversible conversion does not prove correct language or grammar. A model might favor one reading because of formatting or genre, rather than because it is the right decoding.

**Next step.** Test the scoring method on controlled examples, keep missing passages as boundaries, and check source overlap before ranking candidate readings.
''',encoding='utf8')
dump(Path('results/E519/retention_validation.json'),dict(status='pass_coverage_parity_unestablished',external_segments=522,fully_admitted=517,scalar_checks=3087,no_scores=True))
print(dict(sealed=seal('E519',report,'E519 preserves 517 fully roundtripping external segments / 522; 472 / 473 known dictionary values accepted. Legacy TRAIN has 87 ASCII colons and no U+0903; parity remains unestablished, no scoring or repair.',[],'TRAIN-only natural coverage and literal punctuation observation, not language inference',bindings)))
