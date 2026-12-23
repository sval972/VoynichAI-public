from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for n in ['preregistration','input_freeze','output_freeze']:bindings.update(load('data/metadata/E617_'+n+'.json')['bindings'])
verify_bindings(bindings)
for tag in ['E617_CONDITIONAL_TABLE_PREPARATION','E617_CONDITIONAL_SUPPORT_TABLES','E617_INDEPENDENT_CONDITIONAL_TABLE_AUDIT']:check_guard(tag)
a=load('results/E617/v1/independent_conditional_table_audit.json');s=load('results/E617/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['tables']==468 and a['table_counts']=={'COMPLETE':468};report=Path('reports/E617_CONDITIONAL_SUPPORT_TABLE_REPORT.md');assert not report.exists();report.write_text(f'''# E617: conditional support tables for the eighteen observations

## Plain-language explanation

**Question.** For each remaining candidate rule, does any individual Voynich
word have no possible match in our fixed dictionary? If so, that branch would
fail without a difficult whole-key search.

**Approach.** We kept every compatible query-key branch: ten branches for the
eight remaining native word-proposal cases, plus sixteen known controls. For
each branch we listed the possible extra letter assignments supporting each
of eighteen observations, retaining all transcription alternatives. When the
existing key already encodes a dictionary word for an observation, no extra
assignment is needed. We did not require global unambiguity.

**Finding.** All 468 tables are complete and nonempty. Independent checks of
259,980 word/raw pairs agree. All 26 branches remain open, so this test adds
zero native exclusions. The earlier 216 fixed-map exclusions stay excluded.

**Limit.** An explanation for each word separately is not a single explanation
for all words together. Two words can require different values for the same
letter, or use the same code for different letters. These tables do not prove
that a complete shared key exists, and they provide no translation.

**Next.** Check the compatibility of these finite tables. This targets the
remaining shared-key problem while preserving every possible branch, rather
than choosing a favorable first word explanation.

## Registered selection and exact table meaning

All 240 supplied questions from E616 remain. E605's 216 completed native
ordinary negatives transfer by unchanged dictionaries, inventories, alphabets,
code bounds, equations and literal observation prefixes. The other eight
native cases retain all ten E616 mandatory query keys; sixteen supplied known
controls retain their sixteen keys. Selection is adaptive TRAIN analysis and
does not use concurrent E611 outcomes.

A support row fixes only the additional units needed for one dictionary word
to encode one allowed raw option. Its base key plus those bindings denotes a
cylinder of unrestricted complete injective keys. A fully bound supporting word
gives the entire base cylinder, represented by an empty additional row; this
does not claim to enumerate every other lexical explanation. Otherwise every
word/raw pair passing conservative length bounds is checked by the qualified
E615 equation enumerator with mandatory single-unit equations. All original
source versions and complete alphabets are retained. Unused unit assignments
are not pinned to nuisance choices. No global-UD constraint or rendered filter.

The frozen order examines new groups12–17, then6–11, then0–5. All branches
reached all eighteen groups. A complete empty table would be a valid branch
exclusion; none occurred. Nonempty tables can conflict across groups, so all
24 non-prefix-excluded targets are OPEN, never full positives. Controls account
for sixteen; native targets account for eight.

## Correctness, outcomes and preservation

Eight scientific fixtures include 252 exhaustive tiny-cylinder comparisons.
The native auditor reconstructs selection, exact query-branch coverage,
prefix negatives, fully bound word witnesses, every relevant explicit cut
vector and all support rows. It imports neither table builder nor query
enumerator. All 468 tables are COMPLETE, all 259,980 evaluated word/raw pairs
agree, every branch/control remains OPEN, and all five audit gates pass.
Producer body {s['seconds']:.6f} seconds; audit body {a['seconds']:.6f} seconds.
Timings are descriptive under overlapping CPU work. All terminal storage guards
are clean. No new corpus/image/protected-partition exposure, Azure or external
publication/contact. The null exclusion result is retained.

Observation: each individual observation has compatible dictionary support
under every remaining mandatory branch. Inference: this necessary individual
test is too weak to settle the shared-key family; common-assignment compatibility
is the next discriminating task. No language, sound values, historical mechanism,
semantic binding, unique reading or decipherment is established.

Sources: [protocol](../experiments/E617_CONDITIONAL_SUPPORT_TABLE_PROTOCOL.md),
[audit](../results/E617/v1/independent_conditional_table_audit.json),
[summary](../results/E617/v1/summary.json). The original reports and seals remain
unchanged. E616's corrected explanatory edition distinguishes fourteen native
formal-positive cases from sixteen native formal-UD partial keys; its table and
underlying audit were already correct.
''',encoding='utf8');dump(Path('results/E617/retention_validation.json'),dict(status='pass_complete_conditional_support_tables',all_complete=True,questions=240,tables=468,branches=26,new_native_exclusions=0,all_known_controls_unexcluded=True));extras=['src/statistics/conditional_option_table.py','tests/test_conditional_option_table.py','reports/E616_COMPLETE_NATIVE_QUERY_KEY_REPORT_v2.md','logs/E616_case_key_count_correction_v2.json','tools/preserve_E616_case_count_edition_v2.py'];bindings.update({x:sha(x) for x in extras[2:]});print(seal('E617',report.as_posix(),'E617all468conditional tables/259,980word-raw pairs agree;26branches remain OPEN and no new exclusions. Shared-key compatibility next; E616case/key prose correction preserved.',extras,'Complete conditional support tables and necessary per-observation test, no full positive from separate tables',bindings))
