from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E172/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E172_LITERAL_READER_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');M=load(O/'metrics.json');A=load(O/'macro_metrics.json');S=load(O/'subset_metrics.json');groups=('fit01','fit02','fit03','fit04');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine')
def metric(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
def macro(a):return next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(a,'beam32'))
practice=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f'{100*macro(a):.4f}%',str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];background=[];subsets=[]
for a in arms:
 for mode in ('greedy','beam32'):
  old=metric(a,mode,'reused_letter_free_background');new=metric(a,mode,'prospective_Gaussian_background');background.append([a,mode,str(old['nonempty_outputs']),str(old['decoded_codepoints']),str(new['nonempty_outputs']),str(new['decoded_codepoints'])])
 for subset in ('original92','added'):
  selected=[z for z in S if z['arm']==a and z['mode']=='beam32' and z['subset']==subset];n=sum(z['target_codepoints'] for z in selected);e=sum(z['edit_errors'] for z in selected);subsets.append([a,subset,str(sum(z['lines'] for z in selected)),str(n),str(e),f'{100*e/n:.4f}%' if n else 'undefined',str(sum(z['exact_lines'] for z in selected))])
assert t==dict(practice_rows=practice,background_rows=background,subset_rows=subsets)
for rows in t.values():
 for row in rows:assert text.count('| '+' | '.join(row)+' |')==1
assert '## Plain-language explanation' in text and load(O/'validation.json')['status']=='pass'
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=96,table_rows=20));print(load(O/'report_validation.json'))
