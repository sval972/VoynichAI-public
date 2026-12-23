"""Seal E027 independently verified outcomes and research report."""
import re,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_generator_comparison import check_priors
from tools.run_development_models import load,sha,dump
check_priors();O=R/'results/E027/v1';r=load(O/'results.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['tests']==25 and v['reference_tables']==38400
assert v['results_sha256']==sha(O/'results.json') and v['verifier_sha256']==sha('tools/verify_generator_comparison.py') and v['test_log_sha256']==sha(O/'tests.txt')
for p,h in r['provenance'].items():assert sha(p)==h,p
for p,h in r['artifacts'].items():assert sha(O/p)==h,p
cs=load(O/'contrasts.json');assert len(cs)==48
for metric in ['raw_mi_bits','corrected_mi_bits']:
 assert all(x['native_minus_generator'][metric]['minimum']>0 for x in cs)
assert all(x['native_minus_generator']['distinct_fraction']['mean']>0 for x in cs)
assert sum(x['native_minus_generator']['within_conditional_entropy_bits']['mean']>0 for x in cs)==27
docs=['reports/E027_GENERATOR_COMPARISON_REPORT.md','experiments/E027_comparison_protocol_v1.md','experiments/E028_design_brief.md'];links=0
for name in docs:
 p=R/name;s=p.read_text(encoding='utf-8-sig');assert '## Plain-language explanation' in s
 for x in re.findall(r'\]\(([^)]+)\)',s):
  if '://' in x or x.startswith('#'):continue
  q=(p.parent/x.split('#')[0]).resolve();assert q.is_relative_to(R) and q.exists(),(name,x);links+=1
paths=docs+['tools/run_generator_comparison.py','tools/verify_generator_comparison.py','tools/plot_generator_comparison.py','tools/seal_generator_comparison.py','results/E027/v1/results.json','results/E027/v1/validation.json','results/E027/v1/tests.txt','results/E027/v1/matched_comparison.png','results/E027/v1/matched_comparison.svg']+[p.relative_to(R).as_posix() for p in (R/'logs/E027').glob('*') if p.is_file()]
p=R/'results/E027/report_artifact_manifest.json';payload={'status':'pass','local_links':links,'hashes':{x:sha(x) for x in paths}}
if p.exists():assert load(p)==payload;print('E027 seal verified')
else:dump(p,payload);print('E027 sealed',len(paths),'artifacts')
