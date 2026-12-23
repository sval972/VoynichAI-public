from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import seal,check_guard,verify_bindings
p=load('data/metadata/E429_preregistration.json');f=load('data/metadata/E429_completed_producer_binding_v1.json');e=load('data/metadata/E429_execution_binding_v1.json');bindings={**p['bindings'],**f['bindings'],**e['bindings']};verify_bindings(bindings);a=load('results/E429/v1/independent_audit.json');assert a['status']=='pass';guards=[check_guard(t) for t in ['E429_QUALIFICATION','E429_QUALIFICATION_AUDIT','E429_FIXED_ATTRIBUTION','E429_FIXED_ATTRIBUTION_AUDIT']];s=load('results/E429/v1/error_summary.json');c=load('results/E429/v1/comparisons.json');report='reports/E429_FIXED_LITERAL_ERROR_ATTRIBUTION_REPORT.md'
Path(report).write_text('''# E429 — Omissions, combining marks and one timing-limited line

A1/A2 PASS; all three registered exploratory directional predictions PASS. Fixed E428 predictions and literal E402 targets only, zero new model executions or corpus values. Independent audit verifies96graphs,4,824edge multiplicities and every exact Fraction/category/timing summary. Source-free225pairs enumerate6,185complete paths;18fixtures pass. Initial pre-registration U+204A fixture category assumption failed and was corrected in a preserved log; production Unicode classification unchanged.

All32source lines retain336/4,446errors=7.5574% CER and4,322predicted codepoints. Under uniform weighting of all optimal alignments, expected deletions482/3=160.6667, substitutions416/3=138.6667 and insertions110/3=36.6667 sum exactly336. Expected matches12,440/3=4,146.6667. Twenty-seven of32line alignments are ambiguous; these fractions are mathematical attribution weights, not physical-error probabilities. Both32white and32median backgrounds have unique empty-to-empty alignments and zero errors.

| Literal reference class | Target codepoints | Expected deletion + outgoing substitution rate |
| --- | ---: | ---: |
| Combining mark (Unicode M) |313|106/939=11.2886%|
| Whitespace |805|11/483=2.2774%|
| Punctuation (Unicode P, includes Tironian sign) |114|5/38=13.1579%|
| Letter (Unicode L) |3,214|346/4,821=7.1769%|
| Number / other |0 /0|notdefined|

Rates above exclude insertions, whose class refers to an emitted codepoint rather than a reference codepoint. The operation totals include them. Literal Unicode15.1.0 categories do not prove physical glyph boundaries or abbreviation function; no normalization/label edits. Mark error rate exceeds letter rate, but punctuation rate is higher and there is no matched causal comparison of class difficulty.

The already timing-infeasible originalrow16 has86/109errors=78.8991%, while all31feasible lines together have250/4,337=5.7644%. Row16 is retained in the primary all32score; secondary strata are not a repaired score. Its raw image is3,396x526pixels and the fixed120height route givesT100 against minimum110codec steps. Infeasibility proves exact target emission is impossible under that timing budget; it does not explain the magnitude of86errors or isolate vertical detail, horizontal support, handwriting or annotation issues. No additional manual view was made.

Observation: omissions remain the largest expected operation count, combining marks have a higher reference error rate than letters, and the timing-infeasible line is especially poor. Inference: a fixed geometry intervention can distinguish whether extra horizontal timing/support helps at unchanged vertical resolution. Next register one global width multiplier on the same32TRAIN images and64backgrounds, preserving original images/labels and E428 as baseline. No targeted crop, mask repair, label revision, decoder search, native or protected data. Failure/degradation must remain visible; improvement would still confound timing, horizontal glyph shape and receptive support.

Source-model upstream overlap anticipated/unknown; this remains a known-script implementation diagnosis, not fresh generalization or Voynich decipherment. Independent successor arithmetic is derived from the E206 auditor and separate from production attribution; shared Unicode database categories are explicitly not an independent linguistic annotation system. Completed producer outputs were hash-bound before endpoint audit and remain unchanged. Guarded analysis4.95seconds/audit6.94seconds, no physical storage events; source-free qualification guards also clean. All artifacts and previous failures preserved locally; no GPU/Azure resources.

## Plain-language explanation

**Question.** What mistakes does the established reader still make on the known medieval writing?

**Approach.** We compared its fixed readings with the labels, keeping every equally good way of lining up the characters. We counted missing, wrong and extra characters, and checked the line that does not have enough output slots for its answer.

**Findings.** Missing characters are the largest error group. Small combining marks are missed or changed more often than ordinary letters. One difficult line contributes about a quarter of all errors; the other31lines average about5.8errors per100characters.

**Limitations.** The labels are not certified physical glyph identities, and the model may have seen these pages during earlier training. Too few output slots prevent a perfect answer for the difficult line but do not explain all its mistakes. None of this translates Voynich.

**Next step.** Try one fixed increase in horizontal image width on every line, while keeping the height and labels unchanged. That tests whether more horizontal room helps without choosing a crop that makes a troublesome example look better.

[Protocol](../experiments/E429_FIXED_LITERAL_ERROR_ATTRIBUTION_PROTOCOL.md), [exact summaries](../results/E429/v1/error_summary.json), [comparisons](../results/E429/v1/comparisons.json), [independent audit](../results/E429/v1/independent_audit.json).
''',encoding='utf8')
dump(Path('results/E429/retention_validation.json'),dict(status='pass',predictions=a['predictions'],endpoint_graphs=96,edge_multiplicities_checked=4824,ambiguous_source_alignments=27,source_errors=336,source_codepoints=4446,all32_primary_retained=True,no_model_execution_native_protected_or_new_values=True))
note='E429 fixed literal alloptimal attribution:A1/A2+H1/H2/H3PASS;96graphs/4824edges/18fixtures/225exhaustivepairs. Source27/32ambiguous;expected160.667omissions138.667substitutions36.667insertions. Marks11.29% vsletters7.18%;row16infeasible86/109errors vs31feasible250/4337. All32primaryretained/no newmodel/corpus/native. Next preregister globalhorizontalgeometry intervention with unchangedheight/labels and fixedbackgrounds.'
print(dict(sealed=seal('E429',report,note,['tests/test_E429_error_summary.py'],'Fixed exploratory literal error/timing diagnosis, uniform optimal alignments not physical posteriors',bindings)))
