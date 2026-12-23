from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E165/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E165_WEIGHTED_EMPTY_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');m=load(O/'metrics.json');mac=load(O/'macro_metrics.json');arms=('paired_1','mispaired_1','paired_4','mispaired_4');groups=('fit01','fit02','fit03','fit04')
def metric(a,mode,role):return next(z for z in m if (z['arm'],z['mode'],z['role'])==(a,mode,role))
expected=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f"{100*next(z['source_macro_CER'] for z in mac if z['arm']==a and z['mode']=='beam32'):.4f}%",str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];assert t['fit_rows']==expected
assert t['descriptive_pooled_reference_CER']=={a:sum(metric(a,'beam32',g)['edit_errors'] for g in groups)/sum(metric(a,'beam32',g)['target_codepoints'] for g in groups) for a in arms}
expected=[]
for a in arms:
 for mode in ('greedy','beam32'):
  G=metric(a,mode,'reused_letter_free_background');N=metric(a,mode,'prospective_Gaussian_background');expected.append([a,mode,str(G['nonempty_outputs']),str(G['decoded_codepoints']),str(N['nonempty_outputs']),str(N['decoded_codepoints']),str(G['nonempty_outputs']+N['nonempty_outputs'])])
assert t['null_rows']==expected and '## Plain-language explanation' in text
for prefix in ('fit','null'):
 assert t[prefix+'_header'] in text
 for row in t[prefix+'_rows']:assert text.count('| '+' | '.join(row)+' |')==1
fv=load(O/'figure_values.json')
for a in ('paired_1','paired_4'):
 assert fv['fit_CER'][a]==[metric(a,'beam32',g)['CER'] for g in groups]
 assert fv['background_nonempty'][a]==[sum(metric(a,mode,g)['nonempty_outputs'] for g in ('reused_letter_free_background','prospective_Gaussian_background')) for mode in ('greedy','beam32')]
import json,math
obs=load(O/'remaining_false_probability_observation.json');outputs=[json.loads(line) for line in (O/'final_outputs.jsonl').read_text().splitlines()]
for row in obs['observations']:
 z=next(z for z in outputs if (z['arm'],z['mode'],z['index'])==(row['arm'],'beam32',obs['index']));assert row['labels']==z['predicted_codepoints'] and abs(row['selected_probability']-math.exp(z['exact_selected_log_probability']))<1e-14
assert obs['exploratory'] and not obs['weights_or_predictions_changed']
assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=64,tables=2,table_rows=12,figure_points_verified=12));print(load(O/'report_validation.json'))
