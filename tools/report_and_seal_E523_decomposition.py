from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E523_preregistration.json');f=load('data/metadata/E523_output_binding_v1.json');bindings={**p['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E523/v1/summary.json');assert load('results/E523/v1/independent_event_slot_audit.json')['status']=='pass';check_guard('E523_FROZEN_SCORE_DECOMPOSITION');check_guard('E523_EVENT_SLOT_AUDIT')
r=next(r for r in load('results/E523/v1/all_slot_decompositions.json') if r['identity']=='INFERRED_64' and r['order']==5);assert r['changed_word_slots']==6 and r['unchanged_context_spill_slots']==6
report='reports/E523_FROZEN_PRIOR_FAILURE_DECOMPOSITION_REPORT.md';assert not Path(report).exists()
table='\n'.join(f"| {x['source_word_index']} | {x['actual']['word']} | {x['candidate']['word']} | {x['actual_minus_candidate']:+.4f} |" for x in r['differing_slots'] if x['word_changed'])
Path(report).write_text(f'''# E523 — Both changed words and their neighbors drive the wrong winner

This is an exploratory explanation of the already observed E522 failure. No model, candidate, source representation, parameter, scoring mask or ranking changed. All 175,644 word-slot allocations across 82 identities and three context orders reconcile with the frozen scores; 2,870 differing slot rows are retained. Six fixtures pass, and the independent event-ownership and suffix-arithmetic audit reproduces allocations and support counts. Both guards are clean.

The five-character total-score winner INFERRED_64 changes six of the 714 scored source word positions and adds seven character events relative to the actual key. Its full key codepoint cost is 421, versus 415 for the actual key. Its advantage of 3.7186 log units divides into 1.8036 from changed word slots and 1.9150 from six unchanged following-word slots. A slot includes its word plus the following space, or the sentence END. Changes influence later context, so identical next words can receive different probabilities.

| Original TRAIN word index | Actual legacy-view word | Wrong candidate word | Actual minus candidate log contribution |
|---|---|---|---:|
{table}

These are literal token comparisons, not certifications of grammatical Sanskrit. The older source's punctuation and spelling uncertainty can matter; the model was trained on a different corpus. The contribution allocation is an accounting convention, not a causal explanation or semantic label. The unchanged neighboring terms include both gains and losses, all preserved in the detailed output.

There are zero wrong candidates with the same total predicted-event count as the actual key in this fixed 82-identity pool. Therefore this test cannot establish successful selection among equal-length alternatives. A shorter-only rule already places truth first; longer context overturns that answer. No preferred score view, penalty or hyperparameter was tuned to restore the right key.

Next use a separately frozen control where literal character swaps preserve all lengths, with the evaluated source group excluded from its prior training. This tests a narrower question: whether a small prior can distinguish equal-length character mappings beyond character frequencies. Existing exposed TRAIN roles remain unchanged; such an internal control is not fresh manuscript validation, and swaps may make dictionary-invalid words, unlike E522's stronger confusers.

## Plain-language explanation

**Question.** Why did the model prefer the wrong reading?

**Approach.** We kept the model fixed and broke its score into contributions at the original word positions, including effects on the next word.

**Findings.** The wrong winner changes only six scored words. About half of its advantage comes from those changed words and half from how their endings affect the following words' scores. Every wrong candidate is longer than the actual reading, so the earlier test also had a length shortcut.

**Limitations.** Familiar-looking word endings are not proof of the right meaning. The older source also has spelling and punctuation uncertainty. Explaining a failed score does not fix the decoding.

**Next step.** Run a control with equal-length alternatives and a separate training source group, keeping this failure intact.
''',encoding='utf8')
dump(Path('results/E523/retention_validation.json'),dict(status='pass_exploratory_decomposition',allocations=175644,differing_rows=2870,equal_length_wrong_candidates=0,original_failure_and_scores_unchanged=True))
print(dict(sealed=seal('E523',report,'E523 exploratory frozen-score audit: 175644 word allocations; wrong winner changes six words, context spillover at six unchanged neighbors accounts for 1.9150 of 3.7186 log advantage. No equal-length wrong competitor in existing pool; no score rescue.',['src/statistics/word_score_decomposition.py','tests/test_word_score_decomposition.py'],'Exploratory arithmetic decomposition, not semantic or causal interpretation',bindings)))
