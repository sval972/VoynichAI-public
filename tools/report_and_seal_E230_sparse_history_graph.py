from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E230/v1');v=load(O/'validation.json');s=load(O/'summary.json');ex=load(O/'execution.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E230_sparse_history_graph.py')
guards=[check_guard(t) for t in ('E230_sparse_history_graph_v1','E230_independent_sparse_history_graph_v1')]
assert(v['fixtures'],s['short'],s['long'],s['source'])==(51,7752,12,64)
p=Path('reports/E230_EXACT_REACHABLE_HISTORY_REPORT.md');assert not p.exists()
p.write_text(f'''# E230 — Exact parsing with only reachable context histories

2026-10-04. Six equivalence/topology gates **{s['gates']}**; joint **{s['joint_sparse_qualification']}**.

## Question and method

The dense E227graph evaluates every possible previous-letter history at every glyph position, including histories no cipher prefix can produce. Propagate ALLhistories reachable under positive component/channel edges from the initialemptyhistory, then perform the same exact backward dynamic program on those states. No beam, threshold, greedy split, floating-score approximation or legal-state pruning. Exact context-factor caching and selected-stream mass retain the prior semantics; maximum singlepath still differs from maximum combinedplaintextmass.

## Results and verification

All51fixtures pass. Every graphfield exactly reproduces **7,752E227short cases**, **12E227long cases** and **64E228actual-cipher outputs**. All64truth masses, independently recomputed editdistances and exact-message flags agree. A separate literal-catalog prefix enumerator checks every reachable-history set onshortcases; literal-catalog history propagation checks long/sourcecases without importing productiongraphs or edges. Long independent lexicalextrema remain unqualified as in E227; output equivalence doesnot add a new fulllexoracle.

For64sourceoutputs there are **{s['source_reachable_states']:,}reachable states** versus **{s['source_full_history_states']:,}dense states**, a fraction **{100*s['source_state_fraction']:.6f}%**. ALL64sourcecases strictlyreduce states; **{s['short_nonempty_strict_reductions']}** nonemptyshortcases also strictlyreduce. Exact sourcefactorcache entries **{s['source_cache_entries']:,}**. This is a property of these fixedciphercases, not a universal bound or semantic result.

Primary computation takes **{ex['seconds']:.2f}s** for the combinedshort/long/source workload; guard primary **{guards[0]['seconds']:.2f}s**, audit **{guards[1]['seconds']:.2f}s**. Timings are descriptive, not a controlled hardware speedup study. No physical storage events; prior sealed hashes unchanged. Existing cipher/source/model/normalization/roles/results remain unchanged, including E228Latinregression/jointFAIL.

## Limits and next step

Optimization qualifies exact computational equivalence only. It doesnot improve the scientific score, add a historicalkey/family, solve unknown-key search or decipher Voynich. SamealreadyexposedFIT/source outputs only, no new corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact. Next qualify fixed-topology key-dependent compilation, then register actualunknown-key-and-grouping known-answer recovery with explicitbudget/falsepositiveconditions.

## Plain-language explanation

**Question.** Can we make the calculator faster without dropping any possible reading?

**Approach.** We calculate only letter histories that the cipher marks can actually produce, then check the results against the slower calculator.

**Findings.** Every checked result is identical. The practice ciphercases use about{100*s['source_state_fraction']:.3f}%of the slower calculator's context states.

**Limitations.** Faster calculation gives us the same answers, including wrong ones. It doesnot make the scoring rules historically correct.

**Next step.** Use the exact calculation to make simultaneous key/grouping searches practical and test them on known practice texts.

[Protocol](../experiments/E230_sparse_history_graph_protocol_v1.md), [summary](../results/E230/v1/summary.json), [audit](../results/E230/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts=s,plain_language=True,no_pruning_or_recovery_claim=True))
note='E230 exactreachablehistory parser qualified:51fixtures/7752short+12long+64sourcefields exact;25458reachable/17441620dense source states (0.145961%), no possiblehistorypruned. Same wrong/correctoutputs, not newrecovery/score improvement.'
n=seal('E230',p.as_posix(),note,['src/statistics/sparse_trigram_channel_graph.py','tests/test_sparse_trigram_channel_graph.py'],'exact reachable-state optimization, prior cipher predictions/scores/ambiguity preserved; no new recovery or native claim');print(dict(status='sealed',paths=n))
