from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E521_preregistration.json');f=load('data/metadata/E521_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);a=load('results/E521/v1/independent_event_probability_audit.json');assert a['status']=='pass';check_guard('E521_SEGMENT_PRIOR_QUALIFICATION');check_guard('E521_EVENT_PROBABILITY_AUDIT')
report='reports/E521_SEGMENT_CHARACTER_PRIOR_QUALIFICATION_REPORT.md';assert not Path(report).exists()
Path(report).write_text(f'''# E521 — Segment probability arithmetic qualifies; usefulness is untested

Nine scientific fixtures pass. All 147 complete synthetic training configurations and 4,998 saved text scores agree with an independent full-event count construction and recursive probability calculation. The audit checks normalization at {a['normalized_contexts']} stored or declared unseen histories. The registered alpha=0.5 and backoff strength tau=5 are fixed, not selected on natural candidate results.

The finite predicted alphabet consists of training codepoints plus END and UNK. START is only a history sentinel. Every segment resets history and contributes one END event; empty segments are supported. Exact Unicode literals remain separate. Unseen codepoints collapse to UNK, so these are probabilities for a category view, not exact arbitrary-Unicode string probabilities. No normalized spelling or hidden cross-sentence concatenation occurs.

The model reports total natural log probability, mean log probability, event counts and unseen-character counts. Total probability can favor shorter readings; normalization changes the question. A character prior has no independent grammar or meaning supervision. A high score or margin is not a calibrated posterior on cipher keys and cannot certify that the true answer is present.

Both storage guards are clean. No natural text, key candidates, model weights, protected data or native script entered this qualification. Next freeze natural fitting and the known-control evaluation before scores, comparing length, unigram and fixed context orders. Include the known truth as an explicitly oracle-supplied audit control and preserve missing-answer failure.

## Plain-language explanation

**Question.** Does the small model calculate its probabilities correctly?

**Approach.** We tested every combination in a small synthetic set, checked the arithmetic independently, and made sentence starts, endings and unfamiliar characters explicit.

**Findings.** The calculations agree across all tested cases.

**Limitations.** Correct arithmetic does not mean useful predictions. The model may prefer short or familiar-looking wrong readings, and it cannot know whether the correct answer is in a candidate list.

**Next step.** Train on the frozen external texts and test whether context helps select the known correct reading beyond simpler baselines.
''',encoding='utf8')
dump(Path('results/E521/retention_validation.json'),dict(status='pass_source_free_probability_qualification',fixtures=9,models=147,scores=4998,normalized_contexts=a['normalized_contexts'],natural_usefulness_untested=True))
print(dict(sealed=seal('E521',report,'E521 qualifies nine fixtures / 147 synthetic probability models / 4998 scores with independent counts, recursion and normalization; no natural model fitting or candidate scores yet.',['src/statistics/segment_character_prior.py','tests/test_segment_character_prior.py'],'Source-free probability arithmetic, not linguistic usefulness',bindings)))
