from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,seal
reg=load('data/metadata/LR043_scope_registration.json');ret=load('data/metadata/LR043_retention_registration.json');verify_bindings(reg['bindings']);verify_bindings(ret['bindings']);r=load('results/LR043/review.json');verify_bindings(r['raw_return_bindings'])
raw=[]
for p in sorted(r['raw_return_bindings']):
    value=json.loads(Path(p).read_text(encoding='utf8'));raw.append(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False))
assert len(raw)==3 and 'sites.exeter.ac.uk/medievalstudies/2024/05/20' in raw[0] and '403' in raw[1] and 'compression' in raw[2] and 'minim' in raw[0]
assert r['budget_actual']==dict(queries=1,opens=2,finds=2,ordinary_requests=0,downloads=0,views=0) and r['all_budgets_closed'] and r['predictions']==dict(D1='PASS',D2='PASS',D3='NOT_READY')
for s in r['sources']:assert s['summary_words']==len(s['summary'].split())<=reg['source_summary_cap_words'] and s['quote_words']==0
report='reports/LR043_HISTORICAL_MINIM_UNIT_EVIDENCE_REPORT.md';text=Path(report).read_text(encoding='utf8');assert all('**'+k+'.**' in text for k in ('Question','Approach','Findings','Limitations','Next step'));assert all(s['summary'] in text for s in r['sources']);links=re.findall(r'\]\(([^)]+)\)',text);local=[p for p in links if not p.startswith('https://')]
for p in local:assert (Path(report).parent/p).resolve().is_file()
dump(Path('results/LR043/retention_validation.json'),dict(status='pass',all_three_exact_returns_and_budgets_retained=True,full_page_403_preserved=True,summary_counts=[s['summary_words'] for s in r['sources']],local_links=len(local),not_blind_physical_or_native_validation=True));bindings=dict(reg['bindings']);bindings.update(ret['bindings']);bindings['data/metadata/LR043_retention_registration.json']=sha('data/metadata/LR043_retention_registration.json');extras=['literature/notes/LR043_historical_minim_unit_evidence_scope.md']+list(r['raw_return_bindings'])
note='LR043 institutional minim/shared-stroke evidence:D1/D2PASS,D3NOT_READY. Exeterteachingtext describes compound/shared strokes; Cambridgeglossary excerpt only/full403 preserved. 1query/2opens/2finds/0views-downloads,3rawreturns/summary budgets checked. No numeric codebook/EVAmap/language adopted, images/readings unverified. Next separately declared shared-ink/compound-unit known controls; E391FAIL retained.'
print(dict(status='sealed',paths=seal('LR043',report,note,extras,'Bounded institutional historical stroke-unit evidence, no physical or native unit adoption',bindings)))
