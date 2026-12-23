from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E220/v1');v=load(O/'validation.json');s=load(O/'summary.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E220_exact_ngram_key.py') and s['joint_mathematical_qualification']
guards=[check_guard(t) for t in ('E220_exact_ngram_key_v1','E220_independent_exact_ngram_key_v1')]
assert (s['small_ratios'],s['large_ratios'],s['searches'],v['fixtures'])==(9864,48576,3288,20)
p=Path('reports/E220_EXACT_NGRAM_KEY_KERNEL_REPORT.md');assert not p.exists()
p.write_text(f'''# E220 — Exact higher-order key scoring

2026-10-04. All six registered mathematical gates pass. No source or manuscript text is used.

## Question and method

E218's unknown-key benchmark exposed both search and objective failures. Before changing the objective, this experiment qualifies a sparse exact character-context calculation. Order 2 uses a first-character weight followed by adjacent-pair weights. Order 3 uses a first-character weight, first-pair weight and then overlapping triple weights. Separate stream boundaries are preserved. Scores and letter-swap ratios are exact rational numbers; repeated symbol IDs in an affected term are counted once. The older E217 kernel is unchanged.

The fixed search accepts only strictly improving swaps, chooses the maximum exact ratio and uses the lexical pair to break ties. Its 100-step cap and incomplete status remain explicit. A local optimum is not a global optimum or a correct key.

## Results and verification

All **9,864 small-alphabet ratios**, **48,576 23-symbol ratios**, and **3,288 small searches** reproduce independent literal per-position scores and exhaustive small-key move choices. Twenty scientific fixtures pass. Every accepted small-search move strictly improves, no key repeats, and every endpoint has no better one-swap neighbor.

Every order-2 ratio and small trajectory reproduces the sealed E217 artifacts exactly. Global toy endpoint failures by order: **{s['global_endpoint_failures_by_order']}**. Globally tied query/start records by order: **{s['globally_tied_records_by_order']}**. These are dependent generated diagnostics, not independent observations or unknown-key recovery rates. The larger alphabet evaluates ratios only, without a global-search claim.

The verifier imports neither production n-gram kernel nor its counting helper. It independently scores each translated position and enumerates the six toy keys. Arbitrary rational test weights need not be normalized probabilities. Both guarded phases finish successfully without physical storage events. Results, full trajectories, maximizing-key lists, protocol, code and source hashes are retained.

## Limits and next step

Correct arithmetic alone does not fix a deficient objective or a search that stops at a poor local optimum. No true encryption key, language identification, native/CAL/FINAL exposure, GPU, Azure, reset or publication occurs here. E221 will use the already permitted E212 context prefixes to rescore the fixed E218 endpoint keys and audit true keys. Adding a known correct key is an objective diagnostic, never recovery by a solver.

## Plain-language explanation

**Question.** Can we reliably score proposed letter assignments using three-character context?

**Approach.** We checked every letter exchange against a complete recalculation, and checked small searches against every possible assignment.

**Findings.** All calculations agree exactly, and the new method reproduces the older calculation when given the same two-character context.

**Limitations.** This proves the calculation works. It does not show that the score prefers the correct reading or that a search can find it.

**Next step.** Test whether the richer score prefers the known correct keys over the wrong keys from our previous controlled experiment.

[Protocol](../experiments/E220_exact_ngram_key_protocol_v1.md), [summary](../results/E220/v1/summary.json), [independent audit](../results/E220/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts={k:s[k] for k in ('small_ratios','large_ratios','searches','global_endpoint_failures_by_order','globally_tied_records_by_order')},plain_language=True))
n=seal('E220',p.as_posix(),'E220 higher-order exact key mathematics qualified: 20 fixtures, 9,864 small/48,576 large ratios and 3,288 searches; all six gates pass. E217 order-2 artifacts exactly reproduced. Next fixed-candidate score diagnostic.', ['src/statistics/exact_ngram_key.py','tests/test_exact_ngram_key.py','tools/research_checkpoint_helpers.py'],'source-free sparse exact second-order Markov key mathematics, not decipherment')
print(dict(status='sealed',paths=n))
