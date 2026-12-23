from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E173/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert s['full_completed'] and v['status']=='pass';M=load(O/'metrics.json');A=[json.loads(z) for z in (O/'matrix_audits.jsonl').read_text().splitlines()];p=Path('reports/E173_FROZEN_BACKGROUND_REPORT.md');assert not p.exists();alphabet=[None,32]+list(range(1488,1515))+[0xfb4f]
def table(headers,rows):return '| '+' | '.join(headers)+' |\n|'+'---|'*len(headers)+'\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
def selected(z,m):return next(a for a in z['selected_transcripts'] if a['mode']==m)
rows=[[m['arm']]+[m[k] for k in ('constructions','all_frame_blank','greedy_nonempty','beam_nonempty','positive_singleton','positive_singleton_despite_all_frame_blank','beam_exact_beats_empty')] for m in M]
failed=[z for z in A if z['arm']=='paired_fine' and any(t['decoded_length'] for t in z['selected_transcripts'])]
case_rows=[[z['index'],z['nonblank_argmax_frames'],z['collapsed_length'],z['minimum_blank_minus_best_other'],z['maximum_singleton_log_ratio'],selected(z,'beam32')['selected_minus_empty_log_probability'],','.join(f'U+{alphabet[k]:04X}' for k in selected(z,'beam32')['predicted_labels'])] for z in failed]
if case_rows:case_table=table(['Fine paired construction','Nonblank frames','Greedy length','Minimum blank margin','Maximum singleton log ratio','Beam minus empty log mass','Beam codepoints'],case_rows)
else:case_table='No correctly paired fine construction emitted a nonempty transcript.'
text=f'''# E173: What causes the frozen finer reader to answer on synthetic empty images?

## Question and fixed experiment

E169 improved exposed practice reading while failing strict refusal on three synthetic constructions. This registered diagnosis retains every80construction, allfour frozen30classarms and bothdecoders. It changes no weights, labels, objective or cutoff. E172's distinct literal32classreader is excluded. [Protocol](../experiments/E173_frozen_background_protocol_v1.md), [registration](../data/metadata/E173_preregistration.json) and [exposure](../data/metadata/E173_exposure.json) precede reconstructed matrices and diagnostics.

The64oldrasters and16E169Gaussian constructions retain their exact recipes, including fourwhite duplicates and12newnonwhite rasters. Correct/wrongtarget arms remain. All320finiteemission matrices are retained in [matrix ledger](../results/E173/v1/matrix_audits.jsonl) with raster/feature/matrix hashes; all640recreated outputs match [frozen evaluation](../results/E169/v3/final_outputs.jsonl). No manuscript text or pixels are parsed.

## Full construction ledger summaries

{table(['Arm','Cases','All-frame blank','Greedy nonempty','Beam nonempty','Positive singleton','Positive singleton with all-frame blank','Beam exact mass > empty'],rows)}

Counts are descriptive construction counts; shared recipes, duplicate whites and reused controls do not form an independent failure-rate population. A positive singleton means that one complete one-label transcript has greater CTC probability than empty. It is a mathematical model preference, not evidence of ink or glyph truth. A nonpositive maximum singleton does not rule out longer competing transcripts. Beam32 prunes paths and does not guarantee globally exact MAP decoding.

![All frozen construction scores](../results/E173/v1/frame_and_sequence_preferences.png)

The plot retains all construction points; identical rasters can overlap. Its zero lines mark model preferences, not a chosen rejection threshold.

## Paired fine nonempty cases, within the full80case ledger

{case_table}

Nonblank argmax frames expose a local preference in the learned scores. Multiple adjacent same-label frames collapse to one symbol, so decoded length need not equal that frame count. A positive summed singleton ratio can also occur with every frame favoring blank; the full table records whether that separate mechanism occurs here. These diagnoses describe the frozen model's arithmetic and do not causally attribute a failure to a particular source stroke or feature. No background-selected refusal threshold or new loss is proposed as a validated remedy.

## Correctness prediction and limits

The registered audit prediction **{'PASS' if s['primary_audit_prediction_pass'] else 'FAIL'}**. This is a correctness audit, not improved reading. {v['fixture_tests']}fixtures pass. Independent scalar features and saved weights reconstruct320matrices; all640outputs/selected probabilities agree, all{v['graph_singletons']}singleton values agree with separate sequence graphs and{v['independent_interval_sums']}direct interval sums. Maximum scalar emission difference{v['maximum_scalar_emission_difference']:.3g}, interval difference{v['maximum_interval_difference']:.3g} and graph difference{v['maximum_graph_difference']:.3g} remain within preregistered tolerances. Every greedy collapse identity and{v['pruned_bounds']}pruned posterior bounds pass. {v['prior_unique_hash_checks']}priorsealedpath hashes and{v['LR002_hashes_verified']}LR002source/review paths pass. [Validation](../results/E173/v1/validation.json), [summary](../results/E173/v1/summary.json), [metrics](../results/E173/v1/metrics.json).

The singleton path topology is established prior art, including Zeyer et al.2021Lemma3.11, reviewed in [LR002](LR002_CTC_RELIABILITY_REVIEW.md) and [primary paper](https://arxiv.org/pdf/2105.14849v2). Neither that theory nor these synthetic scores identifies a Voynich sound, language or word. Natural-paper refusal, physical contour ownership, target fidelity, unseen-source accuracy and rights remain open. No CAL/FINAL/unselected/author-test/native content, fitting, GPU, Azure, publication or contact is used.

## Next step

[Separate frozen CAL qualification/transport proposal](../experiments/E174_design_brief.md) applies E172's unchanged FIT-defined documentary policy to the previously qualified CAL sources. Its original failure and exposure remain, and insufficient rows must again prevent inference. A later registered natural-paper control can test whether synthetic refusal says anything about actual empty page regions without claiming population calibration.

## Plain-language explanation

We asked why an earlier reader sometimes produced a mark on images constructed to contain no writing. We kept that reader's answers fixed and examined all its empty-picture cases, including the successful ones.

There are two different things to check. The reader can locally prefer a character in part of a picture. Also, the decoding process can add many possible routes to a character and make its total score larger than the score for an empty answer. We counted both, instead of treating a strong-looking blank score as a guarantee.

The paired fine reader produced a nonempty answer on {len(failed)}of80constructions. The tables show the frame preferences and total scores behind each failure. These are reused synthetic pictures, so the counts are not an estimate of how often it will fail on real manuscript pages. Checking the calculations does not turn a false answer into a correct reading.

Next we will evaluate fixed readers under a separate source contract and investigate real empty-paper controls. No Voynich translation has been produced.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(summary_rows=rows,failure_rows=case_rows));print(dict(report=p.as_posix(),fine_failed_cases=len(failed)))
