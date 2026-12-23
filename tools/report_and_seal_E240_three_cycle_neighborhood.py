from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E240/v1');s=load(O/'summary_v2.json');v=load(O/'validation_v2.json');cases=load(O/'case_summaries_v2.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E240_three_cycle_neighborhood_v2.py') and(v['fixtures'],s['independent_full_key_parses'],s['independent_full_message_parses'],s['bound_compatible_completion_checks'])==(95,7592,30368,43516)
guards=[check_guard(t) for t in ('E240_three_cycle_neighborhood_v2','E240_independent_three_cycle_neighborhood_v2')];assert all(g['direct_base_runtime'] for g in guards)
oldguard=load('logs/storage_resume_2026_10_03/E240_three_cycle_neighborhood_v1_guard.json');assert oldguard['worker_returncode']==2 and not oldguard['storage_events'] and oldguard['stop_reason'] is None
snapshot=load(O/'resume_snapshot_v2.json')
for p,h in snapshot['hashes'].items():assert sha(p)==h
table='\n'.join(f"| {r['language']} | {r['improving_swaps']} / {r['equal_swaps']} | {r['improving_cycles']} | {r['pruned_moves']} | {r['old_edit_errors']} → {r['new_edit_errors']} | {r['old_exact_messages']} → {r['new_exact_messages']} | {100*r['old_observed_key_agreement']:.2f}% → {100*r['new_observed_key_agreement']:.2f}% |" for r in cases)
outcome='PASS' if s['english_three_cycle_escape'] else 'FAIL';p=Path('reports/E240_THREE_CYCLE_NEIGHBORHOOD_REPORT.md');assert not p.exists()
p.write_text(f'''# E240 — Three-assignment moves on a documented legacy-score search trap

2026-10-04. Full mathematical/pruning audit passes. The registered English three-cycle objective-escape prediction **{outcome}**. This measures one larger neighborhood under the original E233 score, not global search, normalized-score success or manuscript decryption.

## Fixed question and experiment

E233 documented a badly wrong English endpoint with no improving fully reparsed single swap, despite a higher-scoring true key. We retained the first matching natural3%loss endpoint for Latin and English, with original books, four cipher streams, keys and **unnormalized E233 weights**. Every single swap and both orientations of every three-role cycle is tested:253swaps+3,542cycles=3,795neighbors per case.

We unset the two or three changed key assignments, compute E239's safe partial-key upper score bound, and skip full primary scoring only when the bound cannot exceed the frozen baseline. The independent audit reparses every candidate, including skipped ones. It verifies every two/six compatible whole-key completion at every move. The selected neighbor is the largest strict improvement, ties by complete key then move order. There is no repeated climb or outcome-selected new starting key.

## Results and ground-truth checks

Each source uses the same four repeatedly exposed120-character messages; key ground truth and reading accuracy are examined only after objective selection. Exact-message counts have denominator4 and edits have denominator480.

| Profile | Improving / equal swaps | Improving three-cycles | Primary moves safely pruned | Old → new edits /480 | Old → new exact messages | Old → new observed-key agreement |
|---|---:|---:|---:|---:|---:|---:|
{table}

All253single swaps independently reproduce the earlier stops:zero improvements for both cases, Latinone/Englishthreeequal neighbors. Any larger-neighborhood score improvement does not imply a correct key or reading. All selected texts/keys and adverse changes are retained in the case summaries. Because the score is the original unnormalized objective, this result cannot be transferred to E236's normalized search without a separately registered test.

## Resource-only continuation and verification

The original primary hit its clean20minresourcecap after5,971of7,590moves. Its returncode2, completed chunks, partial progress, code, protocol and guard were retained. A prospectively committed resource-only v2 amendment extended time toonehour, without changing source, hypothesis, score, move order, pruning, tie policy or gates. A snapshot preserves all **{len(snapshot['hashes'])} old files** byte-for-byte before and after continuation and audit. The remaining1,619moves finished in {guards[0]['seconds']:.2f}s. No physical disk failure occurred.

All **95fixtures**, **7,592 independently reparsed baseline/neighbor keys**, **30,368message parses** and **43,516compatible-completion bound checks** pass. Expected full scores use independently renamed books and the older qualified sparse graph, rather than the compiled primary evaluator. Exact bound construction replays the shared qualified E239kernel; this is not a new independent proof of every large factor table. Large lexical fields are shared qualified graph replay, not independent full large lexical extrema.

Full audit {guards[1]['seconds']/60:.2f}min, all prior sealed hashes exact/no physical storage events. Initial actual-worker monitoring and subsequent direct-base guards are documented by OP001; original launcher limitation remains preserved. No native/CAL/FINAL/newsource/public confirmation, GPU, Azure, reset, publication or researcher contact.

## Next step

Complete the separate supplied-length hidden-key diagnosis and freeze the broader known-key benchmark on E243's different sourcegroups. Objective traps, wrong-length readings and uncalibrated source selection remain different problems. A source-free probability-accounting/refusal branch is proposed separately; no acceptance threshold or source-family claim is retrofitted to these cases.

## Plain-language explanation

**Question.** Can changing three key assignments escape a place where changing two gets stuck?

**Approach.** We checked every such change on two fixed practice cases, and a separate program verified even the moves skipped by the speed-up rule.

**Findings.** The English score-improvement prediction was **{outcome.lower()}**. The table reports whether that higher score also improved actual letters and key assignments.

**Limitations.** This is one search step using an older scoring rule on familiar artificial passages. A better score is not automatically a correct reading or a Voynich solution.

**Next step.** Test the current decoder on different passages and finish the test separating known length from key finding.

[Protocol](../experiments/E240_three_cycle_neighborhood_protocol_v1.md), [resource amendment](../experiments/E240_execution_amendment_v2.md), [all case results](../results/E240/v1/case_summaries_v2.json), [audit](../results/E240/v1/validation_v2.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,english_prediction=s['english_three_cycle_escape'],original_resource_cap_and_snapshot_preserved=True,objective_key_reading_separated=True,no_normalized_or_global_or_native_claim=True))
note=f"E240 larger legacy-score neighborhood audited:Englishescape={s['english_three_cycle_escape']};95fixtures/7592independentkeys/30368messageparses/43516completion bounds exact. Original clean5971movecap/56files/resource-only continuation preserved. One neighborhood, objective not decryption/global certificate."
n=seal('E240',p.as_posix(),note,['tests/test_E240_three_cycle_helpers.py'],'fixed legacy-objective three-cycle diagnostic, safe pruning, preserved resource-only continuation; no normalized/global/native recovery claim')
print(dict(status='sealed',paths=n))
