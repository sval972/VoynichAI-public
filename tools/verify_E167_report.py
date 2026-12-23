from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E167/v1');assert not (O/'report_validation.json').exists();text=Path('reports/E167_MASK_SUPPORT_REPORT.md').read_text(encoding='utf-8');t=load(O/'report_tables.json');M=load(O/'metrics.json');A=load(O/'macro_metrics.json');I=load(O/'intervention_manifest.json');groups=('fit01','fit02','fit03','fit04');kinds=('full','unique','ambiguous')
def metric(a,g,k):return next(z['CER'] for z in M if (z['arm'],z['mode'],z['role'])==(a,'beam32',g+':'+k))
expected=[[a,k]+[f'{100*metric(a,g,k):.4f}%' for g in groups]+[f"{100*next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'],z['support'])==(a,'beam32',k)):.4f}%"] for a in ('paired_1','mispaired_1','paired_4','mispaired_4') for k in kinds];assert t['metric_rows']==expected
for profile in t['support_profiles']:
 g=profile['source'];lines={k:[z for z in I if z['source']==g and z['support']==k] for k in kinds};total={k:sum(z['support_pixels'] for z in lines[k]) for k in kinds};assert profile==dict(source=g,rows=len(lines['full']),full_support_pixels=total['full'],unique_support_pixels=total['unique'],ambiguous_support_pixels=total['ambiguous'],ambiguous_fraction=total['ambiguous']/total['full'],empty_unique=sum(z['empty_support'] for z in lines['unique']),empty_ambiguous=sum(z['empty_support'] for z in lines['ambiguous']))
assert t['support_rows']==[[z['source'],str(z['rows']),str(z['full_support_pixels']),f"{100*z['ambiguous_fraction']:.4f}%",str(z['empty_unique']),str(z['empty_ambiguous'])] for z in t['support_profiles']]
for name in ('metric','support'):
 assert t[name+'_header'] in text
 for row in t[name+'_rows']:assert text.count('| '+' | '.join(row)+' |')==1
F=load(O/'figure_values.json');assert F=={a:{g:[metric(a,g,k) for k in kinds] for g in groups} for a in ('paired_4','mispaired_4')};assert '## Plain-language explanation' in text and load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha('reports/E167_MASK_SUPPORT_REPORT.md'),numeric_metric_cells=60,support_table_cells=20,table_rows=16,figure_points_verified=24));print(load(O/'report_validation.json'))
