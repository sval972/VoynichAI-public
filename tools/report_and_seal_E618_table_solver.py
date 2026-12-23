from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
bindings={}
for n in ['preregistration','input_freeze','output_freeze']:bindings.update(load('data/metadata/E618_'+n+'.json')['bindings'])
verify_bindings(bindings)
for tag in ['E618_TABLE_SOLVER_PREPARATION','E618_SOURCE_FREE_TABLE_DECISIONS','E618_INDEPENDENT_TABLE_FULL_KEY_AUDIT']:check_guard(tag)
a=load('results/E618/v1/independent_finite_table_full_key_audit.json');s=load('results/E618/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5']) and a['all_complete'];report=Path('reports/E618_SHARED_TABLE_SOLVER_QUALIFICATION_REPORT.md');assert not report.exists();report.write_text(f'''# E618: qualification of a shared-key table solver

## Plain-language explanation

**Question.** Different word observations may each have an explanation, but
can those explanations agree on one letter rule? E617's separate tables could
not settle that common-key question.

**Approach.** A new solver keeps track of which table rows remain compatible
as letters receive codes. It rejects assignments that give one letter two
codes or give two letters the same code. Before manuscript use, we compared
its answers to exhaustive small-key oracles and large synthetic controls.

**Finding.** All 69,792 qualification questions finished: 54,805 possible and
14,987 impossible, with zero resource censors. Every answer, saved supporting
row and positive unused-letter completion count agrees with the independent
audit. Fourteen correctness fixtures pass.

**Limits.** This is a software result, not a new manuscript reading. It checks
a fixed injective code model and finite tables. A positive is one compatible
partial rule; it is not a unique key, a probability, or a translation. Global
unambiguity is not required by this ordinary-code solver.

**Next.** Separately register its application to all remaining E617 native
query-key branches and the known controls, then independently check native
word equations and original dictionary support.

## Exact semantics and qualification evidence

Inputs are a mandatory partial key and OR groups of partial-binding rows.
A full key must extend the base and one row from every group. Empty groups
are false, empty rows true. Bit masks remove unit-value/code-ownership
conflicts; exhaustive DFS memoizes literal partial assignments and chooses
an unresolved factor with fewest compatible rows. Exact duplicate rows share
computation while retaining an original supporting input-row index.

Every positive binds its base plus supporting rows, with unrestricted original
completion count P(D-s,M-s). The observed row-value pool does not replace the
original code domain. Node/state/time limits return UNKNOWN, never negative.
Index construction is included in the elapsed-time budget. Scope/caps are
frozen in the protocol; no dictionary, UD or semantic assumption is added.

The exhaustive two-unit/length-one matrix contains all 128 subsets of seven
possible partial rows, all 8,256 unordered pairs of factors and all seven base
keys: 57,792 questions, checked against both full keys. Another 10,000 seeded
three-unit/length-two questions are checked against all 120 full keys. The
2,000 original 59/242-atom,37-unit controls comprise 1,000 planted positives
with separately saved full keys and 1,000 literal contradictory-factor cases.
Teacher truth is AUDIT_ONLY and never read by the producer.

The independent auditor imports neither solver nor producer. It checks full
key membership, every saved original row and every positive completion cylinder;
large positives receive independent complete-key extensions and negatives have
literal incompatible factors. All five gates pass. Producer body
{s['seconds']:.6f} seconds; audit body {a['seconds']:.6f} seconds, descriptive
overlapping CPU timings. All terminal storage guards are clean. No new native
text, images, held-out data, Azure, researcher contact or publication.

Observation: all these finite oracle questions agree. Inference: a separately
registered native table application is justified, with native literal checks.
No formal verification, novelty, language identity or decipherment is claimed.

Sources: [protocol](../experiments/E618_FINITE_SUPPORT_TABLE_QUALIFICATION_PROTOCOL.md),
[audit](../results/E618/v1/independent_finite_table_full_key_audit.json),
[summary](../results/E618/v1/summary.json). All source versions and earlier
negative results remain preserved.
''',encoding='utf8');dump(Path('results/E618/retention_validation.json'),dict(status='pass_finite_support_table_shared_key_solver',all_complete=True,questions=69792,fixtures=14,counts=a['counts'],no_native_tables=True));print(seal('E618',report.as_posix(),'E618all69,792shared-table oracle questions/completion cylinders agree:54,805P/14,987I/0UNKNOWN;14fixtures. Native branch compatibility separately registered.',['src/statistics/finite_support_table_decision.py','tests/test_finite_support_table_decision.py'],'Source-free finite support-table common-key solver qualification',bindings))
