from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E169/v3');assert not (O/'report_validation.json').exists();p=Path('reports/E169_FINER_BAND_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');M=load(O/'metrics.json');A=load(O/'macro_metrics.json');groups=('fit01','fit02','fit03','fit04');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine')
def metric(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
expected=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f"{100*next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(a,'beam32')):.4f}%",str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];assert t['practice_rows']==expected;expected=[]
for a in arms:
 for mode in ('greedy','beam32'):
  old=metric(a,mode,'reused_letter_free_background');new=metric(a,mode,'prospective_Gaussian_background');expected.append([a,mode,str(old['nonempty_outputs']),str(old['decoded_codepoints']),str(new['nonempty_outputs']),str(new['decoded_codepoints'])])
assert t['background_rows']==expected
for name in ('practice','background'):
 assert t[name+'_header'] in text
 for row in t[name+'_rows']:assert text.count('| '+' | '.join(row)+' |')==1
F=load(O/'figure_values.json');assert F==dict(practice_CER={a:[metric(a,'beam32',g)['CER'] for g in groups] for a in ('paired_coarse','paired_fine')},background_nonempty={a:[sum(metric(a,mode,g)['nonempty_outputs'] for g in ('reused_letter_free_background','prospective_Gaussian_background')) for mode in ('greedy','beam32')] for a in ('paired_coarse','paired_fine')});prefix=load('results/E169/v1/prefix_validation.json');v=load(O/'validation.json');assert prefix['replayed_unique_updates']==35840 and v['replayed_updates']==117760 and v['total_unique_updates']==153600;assert '## Plain-language explanation' in text and v['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=56,table_rows=12,figure_points_verified=12,prefix_and_resumed_unique_update_accounting_verified=True));print(load(O/'report_validation.json'))
