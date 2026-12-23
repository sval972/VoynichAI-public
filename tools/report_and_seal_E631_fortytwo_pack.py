from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','output_freeze']:b.update(load('data/metadata/E631_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E631_FORTYTWO_GROUP_INPUT_PACK','E631_INDEPENDENT_FORTYTWO_PACK_AUDIT']:check_guard(t)
a=load('results/E631/v1/independent_fortytwo_pack_audit.json');s=load('results/E631/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['pack_ready']
p=Path('reports/E631_FORTYTWO_GROUP_INPUT_PACK_REPORT.md');assert not p.exists();p.write_text('''# E631: forty-two-group models ready for testing

## Plain-language explanation

**Question.** Can the larger evidence sample be added without losing earlier
work or accidentally dropping alternative source readings?

**Approach.** Preserve all eighteen old groups and append twenty-four new ones.
For manuscript cases, compare every permitted reading with the original source
files. For controls, generate new observations with their existing hidden keys.
Keep the actual control keys in a separate audit-only file.

**Finding.** All32models are ready:16manuscript families and16controls, each
with42groups. All72source/type path sets match the full original source files.
Every old prefix and all other model fields remain literal. No cipher search
has run on these larger models.

**Limits.** More observations may invalidate a previously found rule, but that
alone would not reject every possible rule. Two controls fall outside the
current formal solver's conservative fresh-symbol scope. This means unsupported,
not impossible; all16native cases remain within that scope.

**Next.** Check whether previous positive rules extend, recording failed
extensions as needing search, and separately run fresh42group searches. Keep
control keys and guessed meanings out of search inputs.

## Provenance and independent checks

The native pack retains original source versions, alphabets, letter inventories,
vocabularies, directions, L2bound and complete initial Cartesian route union.
Each of256virtual42group members is its exact old18member plus the common24tail;
member recipes and identities are explicit. Identical-tail distributivity
preserves the exact union, but positives cannot be broadcast to every member.

The source-boundary check compares E630scoped paths against all242/59literal
rules in the two original bit files. Producer suffix counts/DFS and independent
forward-position path sets agree for all36ranked types per source. No source
boundary mismatch, censor or empty path occurs. Original six-type route proof
remains E621/E622. Fifteen existing fixtures and126literal parse-oracle cases
pass. The independent auditor reconstructs every added group and control word,
encoding, decoy, teacher-key containment, original domain and fresh count.

All18group prefixes and other model fields are unchanged. All16native and14of16
controls satisfy the E606sufficient F>=Mscope. Scope flags/counts are retained;
no unsupported model is excluded. All five audit gates and both terminal
storage guards pass. No old positive extension is assumed.

No cipher solving, new raw/transcription, witness merge, protected/image
exposure, vocabulary/code-bound widening, GPU/Azure, publication/contact,
original-language identification or decipherment claim.

Sources: [protocol](../experiments/E631_FORTYTWO_GROUP_PACK_PROTOCOL.md),
[audit](../results/E631/v1/independent_fortytwo_pack_audit.json),
[scope](../results/E631/v1/scope_ledger.json),
[member recipes](../results/E631/v1/virtual_member_ledger.json).
''',encoding='utf8');dump(Path('results/E631/retention_validation.json'),dict(status='pass_exact_fortytwo_group_native_control_pack',all_complete=True,pack_ready=True,models=32,groups=42,native=16,controls=16,virtual_native_members=256,source_boundary_records=72,fixtures=15,literal_parse_oracles=126,all_full_source_paths_equal_scoped=True,no_cipher_search=True));print(seal('E631',p.as_posix(),'E631all32forty-two-group models/256virtual native members preserve18prefixes;72full-source path sets agree,15fixtures+126parse oracles. Native16formal scopes supported;2controls unsupported,not negative.',[],'Exact forty-two-group blind pack, full-source boundary and control-generation audit',b))
