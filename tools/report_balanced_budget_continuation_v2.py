from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E162/v2');prefix=load('results/E162/v1/partial_validation.json');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E162_BUDGET_CONTINUATION_REPORT.md');assert not p.exists();old=load('results/E161/v1/metrics.json');new=load(O/'metrics.json');get=lambda rows,a,m,g:next(z for z in rows if (z['arm'],z['mode'],z['role'])==(a,m,g));groups=['fit01','fit02','fit03','fit04'];names=['BnF héb. 1','BnF héb. 102','BnF héb. 103','BnF héb. 104'];arms=['paired_white','paired_varied','mispaired_white','mispaired_varied'];status=lambda b:'PASS' if b else 'FAIL';table=['| FIT source | Reference characters | Round200 paired varied CER | New paired varied CER | New paired white CER | New mispaired varied CER |','|---|---:|---:|---:|---:|---:|'];cells=[]
def c(rows,source,a,m,g,field):
 z=get(rows,a,m,g);val=z[field];display=(f'{100*val:.2f}%' if val is not None else 'N/A') if field=='CER' else str(val);cells.append(dict(source=source,selector=dict(arm=a,mode=m,role=g,field=field),value=val,display=display));return display
for g,name in zip(groups,names):
 row=[name,str(get(new,'paired_varied','beam32',g)['target_codepoints']),c(old,'results/E161/v1/metrics.json','paired_varied','beam32',g,'CER')]+[c(new,'results/E162/v2/metrics.json',a,'beam32',g,'CER') for a in ('paired_varied','paired_white','mispaired_varied')];table.append('| '+' | '.join(row)+' |')
nulltable=['| Arm | Old greedy nonempty | New greedy nonempty | Old beam32 nonempty | New beam32 nonempty | New beam32 inserted characters |','|---|---:|---:|---:|---:|---:|']
for a in arms:
 row=[a.replace('_',' ')]
 for m in ('greedy','beam32'):row.extend([c(old,'results/E161/v1/metrics.json',a,m,'letter_free_background','nonempty_outputs'),c(new,'results/E162/v2/metrics.json',a,m,'letter_free_background','nonempty_outputs')])
 row.append(c(new,'results/E162/v2/metrics.json',a,'beam32','letter_free_background','decoded_codepoints'));nulltable.append('| '+' | '.join(row)+' |')
contrasts=load(O/'budget_contrasts.json');macros='; '.join(q['arm'].replace('_',' ')+f" {100*q['round200_CER']:.2f}% → "+(f"{100*q['round600_CER']:.2f}%" if q['round600_CER'] is not None else 'N/A (incomplete budget)') for q in contrasts if q['arm'] in ('paired_white','paired_varied') and q['mode']=='beam32');C=load(O/'sampling_coverage.json')['coverage'];cover='; '.join(g+f" {z['min_real_exposures_per_row']}–{z['max_real_exposures_per_row']}" for g,z in C.items());errors=[100*get(new,'paired_varied','beam32',g)['CER'] for g in groups if get(new,'paired_varied','beam32',g)['CER'] is not None];range_text=f'{min(errors):.0f}–{max(errors):.0f}' if errors else 'an unmeasured number of';false=get(new,'paired_varied','beam32','letter_free_background')['nonempty_outputs'];run=load(O/'execution.json');old_source_fit=load('results/E161/v1/summary.json');text=f'''# E162: Matched training-budget continuation

2026-10-03. [Original scientific protocol](../experiments/E162_budget_continuation_protocol_v1.md), [execution amendment](../experiments/E162_execution_amendment_v2.md), [summary](../results/E162/v2/summary.json), [independent replay](../results/E162/v2/validation.json), [budget contrasts](../results/E162/v2/budget_contrasts.json).

The amended execution reached cumulative round {s['completed_rounds']} with {s['new_updates_per_arm']:,} new updates per arm in v2 and {s['outputs']:,} final outputs. The verified v1 prefix contributes another {prefix['replayed_new_updates']//4:,} new updates per arm: together {s['new_updates_per_arm']+prefix['replayed_new_updates']//4:,} per arm since round200. Full planned completion: {s['full_budget_completed']}. Registered reading criterion **{status(s['source_fit_prediction_pass'])}**, background-refusal criterion **{status(s['background_refusal_prediction_pass'])}**, joint engineering prediction **{status(s['primary_engineering_prediction_pass'])}**. The separately registered paired-arm macro-improvement prediction **{status(s['secondary_budget_prediction_pass'])}**. Earlier E160/E161 failures remain intact.

## Preserved interruption and resumption

Execution v1 stopped while writing round440; the incomplete archive and all earlier files remain unchanged. Its full-budget prediction could not pass and no final evaluation started. Independent replay verifies the saved prefix through420. Execution v2 resumes that latest verified state, including optimizer moments and sample counts, and repeats the unsaved tail with the original schedule. Only checkpoint serialization changed to buffered, CRC/array/hash-verified output and same-folder rename. The cause of the write failure remains unknown; passing bounded IO probes does not certify the filesystem. The timing cap restarts for the amended execution, while endpoint600 and mathematical/update budgets remain fixed.

## What changed scientifically

Only the optimization budget: resume the same four models at immutable E161 round200, including Adam moments/steps, then continue the identical balanced sample stream and empty-example recipe to the sole planned endpoint600. No feature, architecture, source, label, target donor, optimizer or decoding change. No injection of the previously failing noise raster. No calibration, final, author-test or native text/pixels acquired.

The corpus remains 92 complete qualified line exports/1,816 reference characters across four documentary groups. Every group retains its role and all rows. This is an adaptive FIT continuation chosen after E161failed; it is not a fresh source test or an independent repetition of the earlier trial.

## Same-source reading and budget contrast

{chr(10).join(table)}

Paired beam32 equal-source macro CER: {macros}. CER is edit count divided by reference characters, not a measure of understood meaning. Source-pooling and equal-source averaging differ. The fixed secondary improvement criterion does not replace the stronger joint criterion.

Cumulative real-example repetitions per row: {cover}. Each source has {next(iter(C.values()))['total_draws']:,} positive draws. Additional training still gives unequal repetitions per row because source group sizes differ; no population comparison or causal dataset-size claim follows.

![Matched budget and generated-background contrast](../results/E162/v2/budget_and_refusal.png)

## Letter-free background refusal

All counts below use the unchanged 64-case E156 constructed grid (52 unique rasters; 16 repeated white cases). No writing was inserted. The family/amplitude grid was already known; noise samples used for training have distinct seeds and source-matched lengths.

{chr(10).join(nulltable)}

The paired varied arm emits tav (U+05EA) on the T40horizontal ramp at amplitude64, and medial nun (U+05E0) on the T160Gaussian-noise case, in both decoders. Beam32 additionally emits medial nun on T320Gaussian noiseA64 while greedy stays empty there. Thus improved FIT reading coincides with worse refusal on this grid: one case per decoder at round200 becomes two greedy and three beam cases at round600. These are one-character outputs, not an identified word or sound.

Empty-reference CER remains undefined. A low false-text count can improve while the exact zero-output gate remains failed. Even a full pass on this grid would not certify behavior on real paper, drawings, unknown symbols or unseen nuisance families. Any new failed cases remain in the complete output file; no confidence cutoff or subset was selected from their outcomes.

## Interpretation, limitations and verification

**Observation:** the displayed contrast compares immutable round200 weights with one predeclared continuation endpoint. All other registered choices stay fixed. Reading and generated-background refusal remain separate criteria.

**Inference:** a positive macro gain supports additional-budget benefit in this particular run. It does not establish that budget was the only earlier limitation, that the frontend is sufficient, or that the improvement transfers to another manuscript. A failure of the joint criterion remains a failure even when average practice error improves.

**Unresolved hypotheses:** information loss in the pooled image features, model capacity, source/editorial support and script variation remain plausible limitations. Four literal documentary keys are not certified independent scribes. Supplied contours overlap and do not provide physical glyph truth. Hebrew-letter exports may include Hebrew/Aramaic; no per-line language audit or Voynich sound mapping occurred. Allograph policy, source rights and independent expert review remain open.

70 scientific fixtures pass, including exact uninterrupted-versus-restored model/Adam updates and sampler/empty-occurrence continuation. Independent verification reconstructs {v['independently_reconstructed_sampling_rounds']} new sampling rounds, {v['training_empty_rasters_verified']:,} empty raster hashes, {v['replayed_updates']:,} new updates and {v['checkpoints_verified']} checkpoints. It checks all {v['outputs_verified']:,} outputs, 40 aggregates, eight budget contrasts, {v['independent_graph_probabilities']:,} graph probabilities and {v['pruned_prefix_bounds']:,} prefix lower bounds. Scalar feature difference is at most {v['maximum_scalar_feature_difference']:.3g}. The v1prefix separately verifies {prefix['replayed_new_updates']:,} updates and12checkpoints; combined with v2, {prefix['replayed_new_updates']+v['replayed_updates']:,} new updates since round200 are independently replayed. Parent checkpoint, source pins and prior sealed hashes pass. Live fitting/evaluation took {run['seconds']/60:.2f} minutes on CPU; artifacts {run['artifact_bytes']/1000000:.2f} MB before report/figure. No GPU/Azure, publication or contact.

## Plain-language explanation

**Question:** Is the reader still making many mistakes partly because we stopped its training too early?

**Approach:** We saved every part of the existing training state and gave the same four readers more practice. The pictures, correct and shuffled labels, background rules and decoding stayed the same. We chose the stopping point before running it.

**Findings:** The varied-background reader now needs about {range_text} character corrections per 100 reference characters across its practice pictures. It invents text on {false} of the 64 background construction cases with the probability decoder. The joint target is {status(s['primary_engineering_prediction_pass']).lower()}, while the separate average-improvement test is {status(s['secondary_budget_prediction_pass']).lower()}.

**Limitations:** More practice on the same pictures can improve memorization. We have not yet checked this model on an unseen manuscript, and our generated backgrounds do not represent every real scan. None of these results translates Voynich or identifies its language.

**Next step:** Freeze a focused probability/length diagnosis of the remaining false text, including the case where considering more transcript possibilities emits a letter while greedy decoding stays silent. Keep unseen manuscript groups closed; no new confidence cutoff or noise-case injection is selected.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_numeric_cells.json',cells)
