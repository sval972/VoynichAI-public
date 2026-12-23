from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E296/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['exact_tiny_comparisons']==8 and v['tiny_original_terms']==152 and s['predictions']==v['predictions']
guards=[check_guard(t) for t in ('E296_reverse_open_scaling_v1','E296_independent_scaling_v1')]
report='reports/E296_REVERSE_OPEN_SCALING_REPORT.md';assert not Path(report).exists();records=readgz(O/'case_records.jsonl.gz')
rows='\n'.join(f'| {r["alphabet_size"]} | {r["bound"]} | {r["inventory"]} | {len(r["observation"])} | {r["moments"]} | {r["status"]} | {r["seconds"]:.3f} | {r["analysis"]["growth_states"] if r["status"]=="COMPLETE" else r["reason"]} |' for r in records)
gates='\n'.join(f'- {k}: **{"PASS" if p else "FAIL"}**.' for k,p in s['predictions'].items())
Path(report).write_text(f'''# E296: dimensions and resource limits of exact dictionary-free evidence

Independent retention/tiny-reference audit PASS; {sum(s['predictions'].values())}/4 operational predictions PASS. {s['complete']}/36 cases complete, {s['resource_limited']} resource-limited, {s['time_limited']} time-limited. No limited case is called zero probability or a reading. [Protocol](../experiments/E296_reverse_open_scaling_protocol.md); [validation](../results/E296/v1/validation.json).

## Fixed study and observations

Four supplied alphabets of2/8/24/48 code points, consumption bounds2/8, zero or at most64 deterministic cyclic rules and two nonempty emitted units are fixed before execution. Every source row has EOS probabilityone-half and equal letter probabilities. This deliberately measures dimensions; it is not a realistic fitted source, historical cost estimate or translation accuracy. Each case constructs a new model and uses exact rational arithmetic. Limits remain10,000 action states/100,000 growth states/20seconds per case and900seconds total. All alternatives/path collisions remain present. Evidence-only is measured in32 cases, with4 additional tiny full-moment cases.

| Alphabet | Bound | Inventory | Observed length | Moments | Status | Seconds | Growth states or stop reason |
|---|---|---|---|---|---|---|---|
{rows}

Registered predictions:

{gates}

Worker{s['seconds']:.3f}s, peak{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB. Closed guarded producer/audit times{guards[0]['seconds']:.3f}/{guards[1]['seconds']:.3f}s; no storage event. Completed probabilities are positive/belowone and conditional length posteriors normalize exactly. The4 small full-moment cases conserve action and consumed original counts. The independent forward reference exactly reconstructs8 tiny cases,152 original terms and{v['tiny_labelled_paths']} writing paths. Larger-case probability arithmetic is not independently enumerated here; qualified E295 code hashes and operational outputs are verified. {v['prior_unique_hash_checks']:,} previous hashes remain intact. All cases and incomplete stop reasons are retained.

## Inference and next decision

The immediate operational scaling gate fails. Increasing hardware or removing limits is not yet justified. Inspection of the implementation suggests repeated growth from individual incoming suffix states as a possible cost source; this is an algorithmic hypothesis, not a measured speedup. Qualify a new implementation that merges equivalent growth states across incoming states at fixed observation position/original suffix length/growth depth. Exact probabilities, first moments and all path labels must remain identical; original E295/E296 code/results remain unchanged. Only after independent qualification should a new matched resource study reuse the same cases and limits. No new native/historical/protected data, floating arithmetic, GPU, Azure, semantic mapping, publication/contact or reset.

## Plain-language explanation

**Question.** Can the correct new calculation handle larger alphabets and abbreviations?

**Approach.** Increase those dimensions in fixed artificial examples and stop cases when they exceed the saved limits.

**Findings.** Twelve cases reach their state limits; even some small alphabets become costly with longer abbreviations.

**Limitations.** These are computational tests, not manuscript readings. An unfinished calculation gives no probability or proposed word.

**Next step.** Test whether combining equivalent possibilities earlier removes repeated work while preserving every answer exactly.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True))
n=seal('E296',report,f'Exact reverse-open dimension pilot operational FAIL:24/36 complete,12 resource limits,0time limits,1/4 gates PASS; unchanged fixed caps. Independent retention/8tiny references/152terms PASS; larger arithmetic not separately enumerated. Next qualify shared intermediate growth, no hardware/native/meaning claim.',[],'Synthetic resource limitation measurement with tiny exact reference and preserved failures, not historical scaling or recovery')
print(dict(status='sealed',paths=n))
