from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard,seal
b={}
for n in ['preregistration','output_freeze']:b.update(load('data/metadata/E633_'+n+'.json')['bindings'])
verify_bindings(b)
for t in ['E633_SOURCEFREE_BOOLEAN_QUALIFICATION','E633_INDEPENDENT_BOOLEAN_QUALIFICATION_AUDIT']:check_guard(t)
a=load('results/E633/v1/independent_finite_table_full_key_audit.json');s=load('results/E633/v1/summary.json');assert all(a[k] for k in ['P1','P2','P3','P4','P5'])
p=Path('reports/E633_BOOLEAN_SUPPORT_QUALIFICATION_REPORT.md');assert not p.exists();p.write_text(f'''# E633: exact Boolean choices for shared writing rules

## Plain-language explanation

**Question.** Can a different solver representation enforce the same writing-rule
constraints and potentially handle cases the current search cannot finish?

**Approach.** Represent each possible unit/code pairing as a yes/no choice.
Each unit gets at most one code, each code at most one owner, and every observed
group needs one supported word alignment. Units unused by those alignments
can be filled later from the original allowed code space.

**Finding.** All69,792artificial cases match independent known answers:
54,805possible/14,987impossible/zero unresolved. Every returned partial rule and
its unrestricted completion count passes independent checks. Thirteen new
scientific fixtures pass. The pinned solver runtime is unchanged and verified.

**Limits.** This qualifies correctness, not real-case performance. No control
or manuscript table is searched here. A possible partial rule does not identify
a language, word meaning, readable code or translation. The formulation uses
standard Boolean/cardinality constraints; no general algorithm novelty is claimed.

**Next.** Register a table-only blind replay at both18and42groups, controls
first. Keep previous answers out of fresh search inputs and preserve censors.

## Exactness and original capacity

Selected row literals define an injective partial key. OriginalD>=M ensures
unused units can be assigned distinct remaining literal codewords. They need
no mandatory Boolean choice. Projecting onto the base and one selected row per
group removes incidental model assignments. D<M is independently impossible.
This does not replace the global alphabet by observed codes and does not
establish a full-key-count isomorphism with Boolean models. Counts remain
P(D-s,M-s), unrestricted rather than UD counts.

The independent audit retains E618's exhaustive two/three-unit full-key and
large planted/contradictory oracles, with only source-bound path/fixture-count
substitutions. It imports neither solver engine. All54,805positive cylinders
and all14,987negative outcomes agree. Fixtures additionally cover empty rows
and factors, duplicate provenance, base ownership, original58,806-code capacity,
L1/L2, malformed inputs and size caps returning UNSUPPORTED rather than negative.

Producer body {s['seconds']:.6f}s; independent audit {a['seconds']:.6f}s,
descriptive only. Both terminal storage guards are clean. Formula size, compile,
check and resource limits remain explicit; this qualification produces no
native inference. No source/vocabulary/code-bound change, protected/image
exposure, GPU/Azure, publication/contact or decipherment claim.

Sources: [protocol](../experiments/E633_BOOLEAN_SUPPORT_QUALIFICATION_PROTOCOL.md),
[audit](../results/E633/v1/independent_finite_table_full_key_audit.json),
[runtime](../results/E633/v1/runtime_provenance.json).
''',encoding='utf8');dump(Path('results/E633/retention_validation.json'),dict(status='pass_boolean_cardinality_partial_key_factors',all_complete=True,questions=69792,fixtures=13,possible=54805,impossible=14987,unknown=0,no_native_tables=True));print(seal('E633',p.as_posix(),'E633Boolean/cardinality formulation agrees on69792source-free cases and allpositive completion cylinders:54805P/14987I/0U,13fixtures. No native search; controls-first replay next.',['src/statistics/boolean_support_table_decision.py','tests/test_boolean_support_table_decision.py'],'Independent Boolean-cardinality table existence with original unused capacity',b))
