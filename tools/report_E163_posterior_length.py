from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E163/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');m=load(O/'metrics.json');p=Path('reports/E163_POSTERIOR_LENGTH_REPORT.md');assert not p.exists()
rows=[]
for role in ('original_grid','score_repetition'):
 for arm in ('paired_white','mispaired_white','paired_varied','mispaired_varied'):
  G=next(z for z in m if (z['role'],z['arm'],z['mode'])==(role,arm,'greedy'));B=next(z for z in m if (z['role'],z['arm'],z['mode'])==(role,arm,'beam32'))
  rows.append([role,arm,str(G['cases']),str(G['nonempty_outputs']),str(G['decoded_labels']),str(B['nonempty_outputs']),str(B['decoded_labels']),str(B['nonempty_despite_all_frames_blank'])])
head='| Construction | Model arm | Cases | Greedy nonempty | Greedy labels | Beam nonempty | Beam labels | Beam nonempty, every frame blank |'
table=head+'\n|---|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows)
false=[]
for z in s['original_paired_varied_nonempty']:
 false.append([z['base_index'],','.join(str(k) for k in z['predicted_labels']),str(z['nonblank_argmax_frames']),str(z['all_frames_argmax_blank']),format(z['selected_minus_empty_log_probability'],'.9f')])
fhead='| Original case | Output label IDs | Nonblank best frames | Every frame blank | Selected minus empty log probability |'
ftable=fhead+'\n|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(z)+' |' for z in false)
rep=s['repeated_paired_varied_beam_only'];status1='PASS' if s['prediction1_pass'] else 'FAIL';status2='PASS' if s['prediction2_pass'] else 'FAIL';rtext='\n'.join(f"- {z['base_index']}, repeat {z['repeat']}, T{z['T']}: labels {z['predicted_labels']}, log margin {z['selected_minus_empty_log_probability']:.9f}." for z in rep) or 'No paired_varied repeated-score case met the beam-only prediction.'
text=f'''# E163: Frozen posterior and controlled-length diagnosis

## Question and scope

Does summing alternative CTC paths favor a nonempty transcript on letter-free input, including when the single most likely label at every position is blank? This is an adaptive diagnosis of the fixed E162 round600 models and generated E156 controls. There is no retraining, changed decoder, threshold, acquisition or new manuscript evaluation.

The [protocol](../experiments/E163_posterior_length_protocol_v1.md) and [preregistration](../data/metadata/E163_preregistration.json) were frozen before scoring. A registration Path-versus-string writer error was preserved in [attempt001](../results/E163/registration_attempt_001/failure.json); registration succeeded after that orchestration fix. The first attempted scorer refused the absent registration and never scored a model. Scientific recipes and predictions did not change.

## Construction and outcome

All {s['outputs']} planned outputs completed:64 original grid constructions plus64 software repetitions, four arms and two decoders. The64 original constructions contain52distinct rasters; four lengths of white input each appear four times. Repetition reuses each fixedT40 emission block 1/2/4/8 times. Those are software score matrices, not newly observed or physically reconstructed manuscript scans.

{table}

Exact selected and empty transcript probabilities are evaluated independently of the pruned beam's accumulated mass. Prediction1 is **{status1}**: all nonempty paired_varied original-grid beam outputs must favor their selected transcript over empty, nonvacuously. Prediction2 is **{status2}**: some paired_varied repetition greater than1 must produce a nonempty beam transcript while greedy remains empty.

{ftable}

Controlled paired_varied beam-only repetitions:

{rtext}

These are model likelihood comparisons. A positive log margin says that the selected transcript beats empty under this model; it does not certify writing, glyph identity, source fidelity or language. All-frame blank preferences concern a particular best path. CTC transcript probability adds paths that collapse to the same transcript, so the two questions differ. Score repetition changes the number of alignment opportunities while preserving each repeated position's scores; no claim about physically lengthening a background follows.

## Verification and limitations

{v['fixture_tests']} scientific fixtures pass. The independent verifier reconstructed all {v['score_blocks_checked']} score blocks from the frozen weights and separate raster/scalar-feature code; maximum scalar emission difference{v['maximum_scalar_emission_difference']:.3g}. All{v['outputs_verified']} outputs, all {v['original_E162_outputs_matched']} prior background outputs, {v['repetition_invariants_checked']} repeated-output invariants, {v['independent_graph_probabilities']} graph probabilities, {v['pruned_prefix_bounds']} pruned-prefix bounds and {v['metrics_verified']} metric rows were checked. {v['prior_unique_hash_checks']} prior sealed paths were verified. [Validation](../results/E163/v1/validation.json), [full outputs](../results/E163/v1/outputs.jsonl), [metrics](../results/E163/v1/metrics.json) and [summary](../results/E163/v1/summary.json) preserve every result.

This is a single fixed model endpoint on reused synthetic controls. It is not independent natural-background testing, a population failure rate, or calibration. Best-path silence does not prove absence of a weak writing signal; model preference for text does not prove presence. Beam pruning can still exclude other transcripts. Exact probability of the chosen transcript qualifies that particular comparison rather than proving a globally optimal transcript. No new CAL/FINAL/author-test/native data was exposed; no GPU or Azure resource was needed.

## Next step

The [E164 design](../experiments/E164_design_brief.md) tests an exact one-label path-sum certificate across every frozen matrix. This can separate a model's probability accumulation from a particular beam's search approximation. Keep all failed readiness and refusal endpoints unchanged. A later fixed training comparison can test stronger empty supervision while checking the cost to known-script reading; no outcome-selected rejection threshold is introduced here.

## Plain-language explanation

We asked why a reader sometimes invents a character when given an image with no writing. We kept the trained reader unchanged, checked all previous artificial backgrounds, and then repeated identical internal scores to see what adding more positions does.

The original varied-background reader produced text on {len(false)} of 64 background cases with the more thorough decoder. Prediction 1 {status1.lower()} and prediction 2 {status2.lower()}: the exact numbers and all repetitions are retained above. Choosing blank at every position and choosing an empty complete transcript are different calculations. The thorough decoder adds up many possible placements of a character, so several weak possibilities can compete with silence.

This helps explain software behavior; it does not read Voynich or show which historical letters its marks represent. These backgrounds are artificial, and repeating internal scores is not the same as observing a longer manuscript line. Next we will check the probability calculation directly and use that evidence to choose a controlled improvement, keeping practice accuracy and false readings as separate requirements.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(main_header=head,main_rows=rows,false_header=fhead,false_rows=false));print(dict(report=p.as_posix(),main_rows=len(rows),false_rows=len(false)))
