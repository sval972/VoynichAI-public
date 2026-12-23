from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E474_preregistration.json');f=load('data/metadata/E474_completed_outputs_binding_v1.json')
bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings)
check_guard('E474_AFFIX_CAPACITY');check_guard('E474_AFFIX_AUDIT')
s=load('results/E474/v1/summary.json');a=load('results/E474/v1/independent_affix_audit.json')
assert s['complete_minimum']==a['independent_minimum']==93 and a['optimality_independently_replicated']
report='reports/E474_PANEL_AFFIX_VALUE_CAPACITY_REPORT.md'
Path(report).write_text('''# E474 — Fixed page affixes do not reduce the shared-value inventory

The complete search still requires at least 93 distinct literal value codes among the 99 qualified full peripheral labels. This contradicts the frozen hypothesis of one fixed prefix and suffix per panel around a shared inventory of at most 31 codes. Capacities 12 and 13 are already contradicted by the per-panel lower bound; capacities 30 and 31 are contradicted by the complete cross-panel search.

There were only eight combinations of allowable affixes: panel option counts were 2,1,2,1,1,1,1,2 in lexical panel order. Production visited 33 branch-and-bound nodes without censoring. The independent auditor enumerated all eight combinations directly and reproduced the exact minimum of 93. Nine correctness fixtures passed, including 25 exhaustive toy systems and a censored-but-decisive lower-bound case. No unique affix interpretation is claimed.

The test preserves each complete literal label and permits only prefixes and suffixes shared by every qualified label on a given panel. It does not permit a different edit for each word. Ninety-five unqualified source cases remain in the original 194-locus ledger with their readiness reasons. Removing fixed outer material is one explicit compound model, not a general theory of grammar, numbers, calendars or inscriptions.

This result does not refute the user's calendar suggestion. It concerns peripheral labels on the already exposed TRAIN panels, not central captions. Variable inflection, multiple description roles, star/object names, context-dependent spelling, larger value inventories and other compound structures remain untested. Literal readings and object-to-inscription association remain uncertain. No Gregorian, Hebrew, Muslim or Chinese month name was assigned or fitted.

Outputs were bound before audit. Producer body took 0.20 seconds; guarded production and audit took 3.06 and 2.97 seconds. Physical storage events: none. No new manuscript image or text extraction, protected access, witness merging, retokenization, model, GPU, network or Azure work.

Next prioritize independently constrained image/text roles and known-source decoding controls. Do not add per-label transformations to rescue this failed model.

## Plain-language explanation

**Question.** Could these labels be a fixed bit of page-specific writing wrapped around a month, day or similar small value code?

**Approach.** We tried every beginning and ending shared by all the qualified labels on each page, without changing individual labels.

**Findings.** Even after removing those possible shared pieces, 93 different codes are needed. A shared set of at most 31 values cannot explain them this way.

**Limitations.** The labels might describe stars, objects or other things, and central captions could behave differently. This does not show that the pictures are unrelated to a calendar.

**Next step.** Seek stronger evidence linking a specific picture element to its inscription and test decoding methods on texts whose answers are known.

[Protocol](../experiments/E474_PANEL_AFFIX_VALUE_CAPACITY_PROTOCOL.md), [search](../results/E474/v1/complete_affix_search.json), [independent audit](../results/E474/v1/independent_affix_audit.json).
''',encoding='utf8')
dump(Path('results/E474/retention_validation.json'),dict(status='pass_narrow_affix_model_refuted',
 complete_minimum=93,independently_enumerated=8,general_calendar_or_H013_refutation=False))
print(dict(sealed=seal('E474',report,
 'E474 fixed page-affix compound model still requires 93 shared literal values; all eight combinations independently audited. Nine fixtures pass. General calendar and central-caption hypotheses remain open.',
 ['tools/E474_affix_capacity.py','tests/test_E474_affix_capacity.py'],
 'Exact literal panel-affix capacity constraint, no calendar values or broad hypothesis refutation',bindings)))
