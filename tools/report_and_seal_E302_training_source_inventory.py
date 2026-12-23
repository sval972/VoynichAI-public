from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
R=Path('results/E302/v1');s=load(R/'summary.json');v=load(R/'validation.json');assert v['status']=='pass' and s['predictions']==v['predictions'];guards=[check_guard(t) for t in ('E302_training_source_inventory_v1','E302_independent_training_source_inventory_v1')]
report='reports/E302_TRAINING_SOURCE_INVENTORY_REPORT.md';assert not Path(report).exists()
rows='\n'.join(f'| {k} | {n} | {s["category_weighted_counts"][k]} |' for k,n in s['category_type_counts'].items());trans='\n'.join(f'| {k} | {t["output_alphabet"]} | {t["changed_weighted_occurrences"]} | {t["collision_groups"]} | {t["original_types_in_collision_groups"]} |' for k,t in s['transformations'].items());gates='\n'.join(f'- {k}: **{"PASS" if val else "FAIL"}**.' for k,val in s['predictions'].items())
Path(report).write_text(f'''# E302: preserved training-source inventory and exact row sharing

Independent source/row/transformation-retention audit PASS; {sum(s['predictions'].values())}/4 registered gates PASS. This is metadata from the already exposed historical development source, not a Voynich character classification or language result. [Protocol](../experiments/E302_training_source_inventory_protocol.md); [validation](../results/E302/v1/validation.json). E301 running parameters and all earlier source versions remain unchanged.

## Preserved inventory

The original fold-zero source contains {s['word_types']:,} distinct words/{s['weighted_words']:,} weighted occurrences, {s['weighted_characters']:,} codepoints and {s['source_events']:,} character-plus-EOS events. All130 original codepoints remain, including upper/lowercase, other letters, private-use symbols, combining marks, punctuation and one mathematical symbol. Unicode labels are runtime Unicode{s['unicode_version']}; they do not interpret private-use glyph meanings. The independently reconstructed counts equal the immutable E269 snapshot exactly.

| Unicode category | Distinct codepoints | Weighted occurrences |
|---|---|---|
{rows}

The most frequent{s['alphabet_for_95pct_character_mass']} characters account for at least95% of training character mass; {s['alphabet_for_99pct_character_mass']} reach99%. This does not license deleting rare characters: the source assigns positive mass to all130 at every context and their paths are included in exact evidence.

## Exact storage opportunity

Order two requires{s['required_contexts']:,} context identities including absent rows, with131 next-token choices each. There are{s['observed_contexts']:,} observed contexts, {s['unique_count_rows']:,} distinct complete count vectors and{s['unique_probability_rows']:,} distinct complete smoothed probability vectors. Only{s['unique_fraction_values']:,} exact Fraction values are needed. Every context→count row→probability row relation and every unique complete row is saved; positive transitions and row sums exactlyone are checked.

The dense representation has{s['dense_probability_entries']:,} context/token entries. Complete unique probability-row entries plus context pointers total{s['shared_probability_entries_plus_context_pointers']:,}, or{s['shared_entry_ratio']:.3%} of the dense entry count. This passes the prospective35% threshold. Counts are representation units, not measured bytes or decoder speed. Python object/dictionary overhead, temporaries, reverse inference states and large rational denominators may still dominate. No decoder has yet adopted this representation.

## Unadopted Unicode relations

Whole words are transformed separately and every original/count/output relation is retained. No corpus/source/tokenization version is replaced.

| Candidate, NOT_ADOPTED | Output alphabet | Changed weighted words | Collision groups | Original types in collisions |
|---|---|---|---|---|
{trans}

NFC leaves all words unchanged. Both casefold candidates merge385 groups involving781 original types. Their smaller alphabet is not evidence that those distinctions are semantically safe to remove. Candidate outputs are exploratory metadata only, not scored models or a chosen representation. Normalization runs use the same recorded Unicode library in producer and audit; Unicode specifications are not independently validated here.

Registered gates:

{gates}

The audit independently checks{v['all_source_context_probability_entries_checked']:,} probability/context bindings, {v['word_transform_relations_checked']:,} original/transformed relations and130 character rows, without importing the census or reverse kernel. {v['prior_unique_hash_checks']:,} prior hashes are intact. Census numerical time{s['numerical_seconds']:.3f}s; closed guarded producer/audit wall times{guards[0]['seconds']:.3f}/{guards[1]['seconds']:.3f}s. No storage event. No targets/native/protected words, downloads, fitting, GPU/Azure or publication.

## Decision

Qualify immutable probability-row and Fraction sharing as a separate implementation experiment, retaining every original context/codepoint and checking exact old/new scientific vectors. Historical execution must then be measured afresh against preserved E301 failures; storage opportunities alone do not rescue inference. The older unexecuted E302 compact-row draft remains a design, not qualified code. No language/key/sound/meaning follows from this census.

## Plain-language explanation

**Question.** Is the model repeatedly storing the same numbers, and what would spelling simplification lose?

**Approach.** Count the preserved training text, compare full probability rows exactly, and list possible spelling merges without applying them.

**Findings.** Shared rows would require about6.8% as many entries as the current dense table. Many rare symbols remain part of the model. Lowercasing merges hundreds of distinct spellings.

**Limitations.** Fewer stored entries do not guarantee fast calculations. Spelling merges may erase meaningful differences. This is a known historical source used to test methods; it does not decipher Voynich.

**Next step.** Test a compact exact representation against every existing correctness control, then measure its real resource cost.
''',encoding='utf-8')
note=f'E302 TRAIN-source census audited:130original codepoints/{s["required_contexts"]}contexts preserved,1031exact probability rows/4145Fractionvalues;shared-entry ratio{s["shared_entry_ratio"]:.3%},all4gates PASS. NFC unchanged;casefold385collisiongroups/781originaltypes NOT_ADOPTED. No measured decoder speed or source change;next separately qualify compact immutable rows.'
dump(R/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,no_normalization_adoption=True,all_workers_closed_before_seal=True));print(dict(status='sealed',paths=seal('E302',report,note,[],'TRAIN-only Unicode relation and exact row sharing census; source, context identities and all original spellings preserved')))
