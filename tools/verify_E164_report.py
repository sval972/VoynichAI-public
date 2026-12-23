from pathlib import Path
import sys,json,math,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E164/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E164_SINGLETON_CERTIFICATE_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');m=load(O/'metrics.json');assert t['rows']==[[z['arm'],z['role'],str(z['cases']),str(z['singleton_certificate_cases']),str(z['certificate_despite_all_frames_blank']),str(z['beam_nonempty_without_singleton_certificate']),str(z['beam_multiple_label_cases'])] for z in m];assert t['header'] in text and '## Plain-language explanation' in text
for row in t['rows']:assert text.count('| '+' | '.join(row)+' |')==1
assert all(z['beam_nonempty_without_singleton_certificate']==0 for z in m);fv=load(O/'figure_values.json');sums=[0.,0.,0.]
for path in itertools.product((0,1),repeat=4):
 labels=[k for k,g in itertools.groupby(path) if k!=0];sums[len(labels)]+=math.prod(.8 if k==0 else .2 for k in path)
assert max(abs(a-b) for a,b in zip(sums,fv['toy_probabilities']))<1e-14;outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text().splitlines()];sel=sorted([z for z in outputs if z['arm']==fv['selected_arm'] and z['role']=='score_repetition' and z['base_index']==fv['selected_base']],key=lambda z:z['repeat']);assert fv['repetitions']==[z['repeat'] for z in sel] and fv['singleton_logratios']==[z['best_singleton_logratio'] for z in sel];assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=40,table_rows=8,toy_paths_enumerated=16,figure_points_verified=4));print(load(O/'report_validation.json'))
