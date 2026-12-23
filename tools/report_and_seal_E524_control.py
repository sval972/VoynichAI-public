from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal,check_guard
p=load('data/metadata/E524_preregistration.json');f=load('data/metadata/E524_output_binding_v1.json');plan=load('data/metadata/E524_plan_binding_v1.json');bindings={**p['bindings'],**plan['bindings'],**f['bindings']};verify_bindings(bindings);s=load('results/E524/v1/summary.json');a=load('results/E524/v1/independent_group_swap_audit.json');assert a['status']=='pass';check_guard('E524_FIXED_SWAP_PLAN');check_guard('E524_GROUP_SWAP_PROBABILITY');check_guard('E524_GROUP_SWAP_AUDIT')
table=[]
for fold in s['fold_summaries']:
 ranks=[next(r for r in fold['rankings'] if r['order']==n and r.get('field')=='total_log_probability') for n in [0,2,5]]
 table.append(f"| {fold['fold']} | {fold['evaluation_segments']} | {ranks[0]['oracle_rank_min']} | {ranks[1]['oracle_rank_min']} | {ranks[2]['oracle_rank_min']} | {ranks[2]['oracle_minus_best_wrong']:.4f} |")
report='reports/E524_EQUAL_LENGTH_GROUP_CONTROL_REPORT.md';assert not Path(report).exists()
Path(report).write_text('''# E524 — Context helps in the weaker equal-length character-swap control

The registered five-character-context prediction passes all six internal source-group controls. Each model trains on the other five groups and ranks the supplied literal truth plus 64 fixed letter-swap alternatives. Every alternative has the same character/event count, spaces and sentence boundaries. The prior's two-character and five-character versions place truth strictly first in every group; the character-frequency baseline does not. Total and mean ranks agree here because event counts are equal.

| Internal group index | Evaluated segments | Actual rank, unigram | Actual rank, context 2 | Actual rank, context 5 | Context 5 actual minus best wrong, log units |
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(table)+'''

The length-only baseline ties all 65 readings in each group. There are 384 wrong trial mappings across the six controls, selected before fitting by the frozen hash rule from eligible literal letters. Training support must be at least 20 occurrences; each letter is observed in the evaluated group. Full eligible lists, source identities, selected pairs, fitted counts and all transformed strings are preserved. Each swap is reversible and exchanges two codepoints rather than adding/removing text.

This is useful evidence that local context can add information beyond frequency and length on this narrow task. It does not overturn E522: these swaps can produce dictionary-invalid words, whereas E522's alternatives were all dictionary-compatible and almost entirely correct. The six groups are already exposed PRIOR_TRAIN, conservatively coupled by title prefixes; they are not fresh validation and independent textual provenance is unestablished. The truth is explicitly supplied among a finite list, not recovered from unrestricted cryptanalysis. No historical cipher or Voynich glyph model is proposed.

Removing truth still makes raw ranking choose a wrong alternative. No calibrated abstention rule exists. Higher likelihood or a margin does not certify that a true key is present or that a reading has the right meaning.

Sixteen correctness fixtures pass. Independent pair selection, source-group exclusions, full event-count construction, Unicode translate/involution and suffix arithmetic reproduce all six models and 100,815 per-segment scores, aggregates and ranks. All three storage guards are clean. The producer and auditor each finish in about 15 guarded seconds, below the conservative estimate; results occupy about 46.8 MB before report/seal metadata. No GPU/Azure, protected text, native views, source repair or model tuning occurred.

Next freeze a genuinely previously unopened external validation control before acquiring its values, using the unchanged model, parser, coverage gates and score rules. Evaluate useful prediction and equal-length controls without tuning on that result. Retain the harder known-source failure and missing-answer limitation. The manuscript's unknown physical units and broader cipher mechanisms remain separate unresolved questions.

## Plain-language explanation

**Question.** Does context help when a shorter reading cannot win automatically?

**Approach.** We swapped pairs of letters while keeping all lengths fixed. For each source group, the model learned only from the other groups, then compared the unchanged reading with 64 altered readings.

**Findings.** Context selected the unchanged reading in all six groups. Letter frequency alone did not, and length could not distinguish them.

**Limitations.** Swapping letters can make obviously unfamiliar words. This is easier than choosing between almost-correct readings made entirely of dictionary words, where the previous test failed. These sources had already been inspected, so this is an internal method check.

**Next step.** Freeze the next evaluation and test unopened external text. Keep the earlier failure visible; this positive control does not decipher Voynich.
''',encoding='utf8')
dump(Path('results/E524/retention_validation.json'),dict(status='pass_internal_equal_length_control',P1=s['P1'],folds=6,wrong_trials=384,segment_scores=100815,not_fresh_validation=True,hard_dictionary_confuser_task_still_failed=True))
print(dict(sealed=seal('E524',report,'E524 internal equal-length controls: all six groups truth rank 1 at context 2/5, unigram ranks 4/9/7/6/5/10; 384 fixed swaps / 100815 segment scores independently checked. Weaker than dictionary-compatible E522, already exposed TRAIN, no decipherment.',['src/statistics/character_swap_control.py','tests/test_character_swap_control.py'],'Internal source-group-excluded equal-length character controls, not fresh validation',bindings)))
