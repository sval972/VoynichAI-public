from pathlib import Path
import sys,re,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E173/v1');assert not (O/'report_validation_v2.json').exists();M=load(O/'metrics.json');A=[json.loads(z) for z in (O/'matrix_audits.jsonl').read_text().splitlines()];rows=[[m['arm']]+[m[k] for k in ('constructions','all_frame_blank','greedy_nonempty','beam_nonempty','positive_singleton','positive_singleton_despite_all_frame_blank','beam_exact_beats_empty')] for m in M];alphabet=[None,32]+list(range(1488,1515))+[0xfb4f]
def selected(z,m):return next(t for t in z['selected_transcripts'] if t['mode']==m)
fail=[z for z in A if z['arm']=='paired_fine' and any(t['decoded_length'] for t in z['selected_transcripts'])];cases=[[z['index'],z['nonblank_argmax_frames'],z['collapsed_length'],z['minimum_blank_minus_best_other'],z['maximum_singleton_log_ratio'],selected(z,'beam32')['selected_minus_empty_log_probability'],','.join(f'U+{alphabet[k]:04X}' for k in selected(z,'beam32')['predicted_labels'])] for z in fail];assert load(O/'report_tables.json')==dict(summary_rows=rows,failure_rows=cases);p=Path('reports/E173_FROZEN_BACKGROUND_REPORT_explained.md');text=p.read_text(encoding='utf-8');assert '## Plain-language explanation' in text
for row in rows+cases:assert text.count('| '+' | '.join(map(str,row))+' |')==1
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
points=load(O/'figure_points.json');assert points==[dict(arm=z['arm'],index=z['index'],x=z['minimum_blank_minus_best_other'],y=z['maximum_singleton_log_ratio'],beam_nonempty=selected(z,'beam32')['decoded_length']>0) for z in A]
edition=load(O/'explanatory_edition.json');assert sha(edition['original_report'])==edition['original_sha256'] and sha(edition['explanatory_report'])==edition['explanatory_sha256'];assert len(fail)==3 and all(z['nonblank_argmax_frames']==1 for z in fail) and not any(z['all_frames_argmax_blank'] and z['maximum_singleton_log_ratio']>0 for z in A)
assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation_v2.json',dict(status='pass',report_sha256=sha(p),numeric_cells=28+5*len(cases),summary_rows=4,failed_fine_rows=len(cases),figure_points=320));print(load(O/'report_validation_v2.json'))
