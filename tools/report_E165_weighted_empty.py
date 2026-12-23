from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E165/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');assert s['full_budget_completed'];m=load(O/'metrics.json');mac=load(O/'macro_metrics.json');arms=('paired_1','mispaired_1','paired_4','mispaired_4');groups=('fit01','fit02','fit03','fit04');p=Path('reports/E165_WEIGHTED_EMPTY_REPORT.md');assert not p.exists()
def metric(a,mode,role):return next(z for z in m if (z['arm'],z['mode'],z['role'])==(a,mode,role))
def macro(a):return next(z['source_macro_CER'] for z in mac if z['arm']==a and z['mode']=='beam32')
rows1=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f'{100*macro(a):.4f}%',str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];h1='| Model arm | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact FIT lines |';table1=h1+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows1)
roles=('reused_letter_free_background','prospective_Gaussian_background');rows2=[]
for a in arms:
 for mode in ('greedy','beam32'):
  G=metric(a,mode,roles[0]);N=metric(a,mode,roles[1]);rows2.append([a,mode,str(G['nonempty_outputs']),str(G['decoded_codepoints']),str(N['nonempty_outputs']),str(N['decoded_codepoints']),str(G['nonempty_outputs']+N['nonempty_outputs'])])
h2='| Model arm | Decoder | Reused nonempty /64 | Reused labels | New-noise nonempty /16 | New-noise labels | Total nonempty /80 |';table2=h2+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows2);micro={a:sum(metric(a,'beam32',g)['edit_errors'] for g in groups)/sum(metric(a,'beam32',g)['target_codepoints'] for g in groups) for a in arms};difference=100*(macro('paired_4')-macro('paired_1'));status=lambda key:'PASS' if s[key] else 'FAIL';false=[z for z in [json.loads(line) for line in (O/'final_outputs.jsonl').read_text().splitlines()] if z['role'] in roles and z['arm']=='paired_4' and z['decoded_length']>0];ftext='\n'.join(f"- {z['mode']}, {z['role']}, {z['index']}: codepoints {z['predicted_codepoints']}." for z in false) or 'No paired_4 nonempty output in either generated-background role.'
all_outputs=[json.loads(line) for line in (O/'final_outputs.jsonl').read_text().splitlines()];observed=[]
for arm in ('paired_1','paired_4'):
 z=next(z for z in all_outputs if (z['arm'],z['mode'],z['index'])==(arm,'beam32','prospective_Gaussian:320:64'));observed.append(dict(arm=arm,labels=z['predicted_codepoints'],selected_probability=float(__import__('math').exp(z['exact_selected_log_probability']))))
assert observed[0]['labels']==observed[1]['labels']==[1500]
assert all(metric(a,mode,'reused_letter_free_background')['nonempty_outputs']==0 for a in ('paired_1','paired_4') for mode in ('greedy','beam32'))
probability_observation=f"Exploratory retained-case observation: both correctly paired models are empty on all 64 reused background cases in both decoders. All their false outputs occur on newly seeded noise. On prospective T320/A64 noise, both select codepoint 1500 (U+05DC); exact transcript probability is {100*observed[0]['selected_probability']:.2f}% for ordinary weight and {100*observed[1]['selected_probability']:.2f}% for stronger empty weight. Stronger training reduces the number of false cases while increasing the model probability of this remaining false answer. These are model probabilities, not probabilities of correct reading."
dump(O/'remaining_false_probability_observation.json',dict(exploratory=True,index='prospective_Gaussian:320:64',observations=observed,weights_or_predictions_changed=False))
text=f'''# E165: Matched stronger-empty objective continuation

## Question and scope

Can one fixed stronger empty-target loss reduce invented text without sacrificing too much reading accuracy? This is an adaptive matched training comparison on the same 92 FIT lines from four documentary groups as E161/E162. Known Hebrew/Aramaic editorial targets are positive-control material; they are not evidence that Voynich is Hebrew. [Protocol](../experiments/E165_weighted_empty_protocol_v1.md), [preregistration](../data/metadata/E165_preregistration.json) and [exposure](../data/metadata/E165_exposure.json) were frozen before model updates.

The original E162 paired_varied/mispaired_varied models and complete Adam states were cloned into empty coefficients 1 and 4. All four arms share the same source sampling, generated-empty recipes and fixed extra 200 rounds. Real objective normalization, model architecture, input features, optimizer, clipping, decoder and references remain fixed. Multiplying the empty loss before optimizer clipping/Adam is the experimental recipe; it does not make parameter updates exactly four times larger. No coefficient grid, confidence threshold or intermediate checkpoint was selected.

## Practice reading

All 800 cumulative rounds, 51,200 new updates across the four arms and {s['outputs']} planned outputs completed. The endpoint was frozen before inference. Each FITsource has 6,400 cumulative real draws; group sizes remain 47/8/29/8, with 1,816 total reference characters. Practice references and model endpoints are adaptive controls, not unseen-source evidence.

{table1}

Equal-source averages give each documentary source equal weight. Descriptive pooled-reference CER is {100*micro['paired_1']:.4f}% for paired_1 and {100*micro['paired_4']:.4f}% for paired_4; this different weighting is not the registered reading-cost endpoint. Character errors are insertions,deletions and substitutions relative to the declared whole-line editorial reference; they are not one-minus-a probability of correct reading.

## Generated-background refusal

The original 64-case grid is reused and exposed. The 16 new Gaussian construction cases use a frozen new seed formula and the same four lengths/four amplitudes. Four A0 whites duplicate existing white, leaving twelve newly seeded nonwhite rasters. Generated backgrounds are not a representative natural-paper sample. Every construction is retained and role metrics remain separate.

{table2}

{probability_observation}

Paired_4 nonempty background outputs:

{ftext}

![Practice reading and finite background refusal](../results/E165/v1/reading_and_refusal.png)

## Registered predictions

- Practice readiness: **{status('source_fit_prediction_pass')}**, every paired_4 beam source CER <=50% and strictly below its corresponding mispaired_4 source.
- Strict refusal: **{status('background_refusal_prediction_pass')}**, both paired_4 decoders empty on all 80 background constructions.
- Reading-cost limit: **{status('reading_tradeoff_prediction_pass')}**, paired_4 equal-source beam CER <=paired_1 plus 5 percentage points. Observed signed difference is {difference:.4f} percentage points.
- Joint engineering readiness: **{status('primary_engineering_prediction_pass')}**, all fixed work and all three preceding components.
- Secondary false-output improvement: **{status('secondary_null_improvement_pass')}**, paired_4 beam total nonempty count strictly below paired_1.

A joint failure remains a failure even if individual components improve. A pass would establish only these finite practice/generated-control endpoints, without certified physical glyph truth, natural-negative robustness or manuscript transport. The single seed and shared training samples do not support a population confidence interval or universal causal effect.

## Verification and preservation

{v['fixture_tests']} fixtures pass, including coefficient derivatives and exact restoration/writer controls. The independent verifier reconstructed {v['independently_reconstructed_sampling_rounds']} resumed sampling rounds,6,400 training background rasters, all {v['replayed_updates']} new updates and {v['checkpoints_verified']} checkpoints. It checked all {v['outputs_verified']} outputs, {v['metrics_verified']} metric rows, {v['independent_graph_probabilities']} independent graph probabilities and {v['pruned_prefix_bounds']} beam bounds, plus 12 new nonwhite raster identities and {v['prior_unique_hash_checks']} prior sealed paths. Maximum independently reduced feature difference is {v['maximum_scalar_feature_difference']:.3g}. [Validation](../results/E165/v1/validation.json), [all outputs](../results/E165/v1/final_outputs.jsonl), [metrics](../results/E165/v1/metrics.json), [summary](../results/E165/v1/summary.json) and [endpoint freeze](../results/E165/v1/final_model_freeze.json) preserve the result.

E160's volume failure and all earlier failed reading/refusal endpoints remain unchanged. The E162 IO failure and verified resumption are retained. New checkpoints use the previously tested buffered verified writer. No new manuscript source was acquired; CAL/FINAL/unselected/author-test/native final closures remain intact. No GPU or Azure resource was used.

## Next step

The [E166 proposal](../experiments/E166_design_brief.md) freezes all four models and the complete evaluation contract before opening the two documentary CAL sources. All model arms are evaluated without selecting a practice winner; source identity/editorial policy/geometry and incidental literature exposure remain qualified. No CAL text may enter feature design or fitting before that documented frozen evaluation, and no same-CAL tuning follows a failure.

## Plain-language explanation

We asked whether teaching the reader more strongly to stay silent on empty examples would reduce invented characters. We copied the same trained readers and continued them with identical practice material; one copy gave empty examples their usual weight, and the other gave them four times the weight. We also included some newly generated noise images that were not used to choose the setting.

The stronger-empty reader averages about {100*macro('paired_4'):.1f} character corrections per 100 reference characters across the four practice manuscripts, giving each manuscript equal weight, compared with {100*macro('paired_1'):.1f} for the usual-weight copy. Its strict no-false-text check {'passed' if s['background_refusal_prediction_pass'] else 'failed'}, and its complete registered readiness check {'passed' if s['primary_engineering_prediction_pass'] else 'failed'}. Both readers stay silent on the old background grid, but the new noise images still expose false answers. The stronger reader assigns about 73% model probability to one invented answer; that number is not a 73% chance that it read real writing. The tables retain every failure and the separate practice-versus-empty results.

These are practice pages and artificial backgrounds, so they cannot tell us how well it reads a different historical manuscript or whether Voynich marks mean these letters. No decipherment or language identification follows. Next we will lock the readers and evaluate the reserved calibration manuscripts under a separate frozen plan, keeping the final-test manuscripts closed.
''';p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(fit_header=h1,fit_rows=rows1,null_header=h2,null_rows=rows2,descriptive_pooled_reference_CER=micro));print(dict(report=p.as_posix(),fit_rows=4,null_rows=8))
