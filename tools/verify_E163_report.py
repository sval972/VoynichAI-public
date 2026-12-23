from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E163/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E163_POSTERIOR_LENGTH_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');assert '## Plain-language explanation' in text
m=load(O/'metrics.json');summary=load(O/'summary.json');expected=[]
for role in ('original_grid','score_repetition'):
 for arm in ('paired_white','mispaired_white','paired_varied','mispaired_varied'):
  G=next(z for z in m if (z['role'],z['arm'],z['mode'])==(role,arm,'greedy'));B=next(z for z in m if (z['role'],z['arm'],z['mode'])==(role,arm,'beam32'));expected.append([role,arm,str(G['cases']),str(G['nonempty_outputs']),str(G['decoded_labels']),str(B['nonempty_outputs']),str(B['decoded_labels']),str(B['nonempty_despite_all_frames_blank'])])
assert t['main_rows']==expected
assert t['false_rows']==[[z['base_index'],','.join(str(k) for k in z['predicted_labels']),str(z['nonblank_argmax_frames']),str(z['all_frames_argmax_blank']),format(z['selected_minus_empty_log_probability'],'.9f')] for z in summary['original_paired_varied_nonempty']]
for prefix in ('main','false'):
 assert t[prefix+'_header'] in text
 for row in t[prefix+'_rows']:assert text.count('| '+' | '.join(row)+' |')==1
assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),tables=2,numeric_cells=sum(len(z)-2 for z in t['main_rows'])+sum(2 for z in t['false_rows']),main_rows=len(t['main_rows']),false_rows=len(t['false_rows'])));print(load(O/'report_validation.json'))
