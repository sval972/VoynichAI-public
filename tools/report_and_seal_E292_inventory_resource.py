from pathlib import Path
from collections import defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E292/v1');s=load(O/'summary.json');v=load(O/'validation.json');resources=load(O/'resources.json');assert v['status']=='pass' and v['joint_operational_pass'];guards=[check_guard(t) for t in ['E292_inventory_resource_pilot_v1','E292_independent_inventory_resource_v1']];report='reports/E292_PROPOSED_INVENTORY_RESOURCE_REPORT.md';groups=defaultdict(list)
for r in resources:groups[r['variant'],r['inventory']].append(r)
table=[]
for (variant,inventory),rows in groups.items():table.append(f"| {variant} / {inventory} | {sum(r['rules'] for r in rows)} | {sum(r['groups'] for r in rows)} | {sum(r['signature_groups'] for r in rows):,} | {sum(r['warm_seconds'] for r in rows):.3f} | {max(r['warm_seconds'] for r in rows):.3f} |")
projection=sum(r['warm_seconds'] for r in resources)
Path(report).write_text(f'''# E292: complete proposed-rule execution is affordable

All four registered execution gates and the independent arithmetic audit PASS. Every OLD100/EXPANDED1000 × TOP1/TOP3 inventory is retained, including all annotation mismatches. This pilot fits no parameters and evaluates no target words. E291's expanded TOP3 precision failure remains. [Protocol](../experiments/E292_proposed_inventory_resource_protocol.md); [validation](../results/E292/v1/validation.json).

## Unchanged probabilities and measured costs

Use the supplied E280 closed source prior, marker/literal identities, bound eight and wildcard background1/1000, with every proposed rule weight fixed at one. The qualified full future-availability signatures share calculations only for equivalent originals. Compile complete finite-lexicon inverses and compare candidates with the sealed E280/E290 censuses. Each full-fold expectation runs cold and warm; both complete statistics are saved and agree exactly.

| Sample / inventory | Rules across five folds | Raw groups | Signature groups | Sum warm seconds | Maximum fold seconds |
|---|---|---|---|---|---|
{chr(10).join(table)}

All20 fold/inventory expectations cover6,990 raw group records and749,632 candidate bindings. Maximum warm full-fold expectation{s['max_warm_seconds']:.3f}s meets the five-second gate. Peak working set{s['memory']['peak_working_set_bytes']/2**20:.1f}MiB meets1.5GiB; producer{s['seconds']:.1f}s meets180seconds. Completeness and exact cold/warm repeat equality pass. More rules produce more distinct availability classes and cost; this is measured execution, not improved recovery.

A simple projection of60 repeats over all20 fitted conditions is about{projection:.1f}minutes for expectation scoring alone (60× summed warm seconds, divided by60). Fitting adds compilation, Newton steps, checkpoint serialization and evaluation; parameter-dependent execution/other machine load can change timing. This is a planning estimate, not a measured training run or speed guarantee. Budget roughly30–60minutes producer and30–60minutes audit before launching the forthcoming comparison, with explicit capped/checkpointed phases.

## Independent checks and limits

The reference first agrees with6,086 exact E285 path cases. It separately reconstructs full spelling availability, suffix likelihoods and successful-prefix moments. It checks all20 training likelihoods and saved cold/warm equality, all6,990 observation evidence/posterior/context/rule/background records,749,632 original probabilities/posteriors and {v['grouped_word_moment_checks']:,} grouped moment calculations. Thirty-one scientific fixtures pass, all candidates match earlier complete censuses, and {v['prior_unique_hash_checks']:,} prior unique hashes remain intact. Timing/memory snapshots come from the producer; the audit checks their recorded gate arithmetic, not a second producer benchmark.

Audit numerical time {v['seconds']:.1f}s. Both actual-PID guarded workers closed successfully before sealing, with no storage events or failures. No fitted parameters, annotation-based rule removal, target/native/protected text, GPU, Azure, downloads, reset, publication or external contact. Known language/dictionary/literal/marker supervision, repeated historical development and closed-source omissions remain.

## Next experiment

First qualify exact application checkpoint continuation of the unchanged EM updates on four source-free controls: uninterrupted versus7→23→60 saved/reloaded iterations. A resumed endpoint must reproduce exactly, and historical checkpoints must bind all source/model/code hashes. This does not promise recovery from torn filesystem writes; actual storage events still require stopping and notification.

Then separately register one bounded sample-size × TOP1/TOP3 recovery comparison with uniform versus learned weights. Keep all false proposals and the same fixed prior/background, retain full support gaps/infinite losses and the RAW density reference, and report ties/high-posterior wrong guesses without calibration claims. Fixed ridgeone changes relative regularization with sample count; do not add a penalty/restart grid. The control must improve actual recovery before informing any unknown-literal/source work. It cannot itself provide a Voynich reading.

## Plain-language explanation

**Question.** Can we afford to test the larger sets of possible abbreviation meanings without cutting corners?

**Approach.** I ran all four rule sets on their complete fitting samples, repeated each calculation, and checked them with a separate probability method.

**Findings.** The calculations agree, and they fit easily in memory. The slowest complete fold takes under four seconds once prepared, so a full training comparison should take tens of minutes.

**Limitations.** This is a cost and correctness test. It does not show that the extra meanings are right; many already fail the annotation check. Actual word recovery is still to be tested.

**Next step.** Verify reliable checkpoint continuation, then run the registered recovery comparison with every proposed rule retained.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),plain_language_complete=True,all_workers_closed_before_seal=True,planning_expectation_minutes=projection,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E292',report,'All-four-inventory execution pilot verified:20 expectations/6,990 observations/749,632 candidate checks; all4resource gates PASS, maximum warm3.847s/196MiB peak/126.7s producer. Cold/warm full records identical. Next source-free exact checkpoint qualification, then bounded matched recovery comparison; false rules and prior proposal failure retained.',[],'Complete probability execution/resource qualification for proposed historical inventories, no fitting/recovery/native claim')
print(dict(status='sealed',paths=n))
