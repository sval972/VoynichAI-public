from pathlib import Path
from datetime import datetime,timezone
import sys,ast,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit,check_guard
reg=load('data/metadata/E237_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
check_guard('E237_iid_emission_qualification_v1')
failed=load('logs/storage_resume_2026_10_03/E237_independent_iid_emission_qualification_v1_guard.json');assert failed['worker_returncode']==1 and not failed['stop_reason'] and not failed['storage_events']
assert 'KeyError: ' in Path('logs/storage_resume_2026_10_03/E237_independent_iid_emission_qualification_v1.log').read_text(encoding='utf-8')
src=Path('tools/verify_E237_iid_emission_qualification.py');dst=Path('tools/verify_E237_iid_emission_qualification_v2.py');assert not dst.exists()
text=src.read_text(encoding='utf-8')
old="active='abcdefghiklmnopqrstu xyz'.replace(' ','');assert len(active)==23"
replacement="clean=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='clean_line')\npairs=sorted((n.args[0].value,n.args[1].value) for n in ast.walk(clean) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='replace' and len(n.args)==2 and all(isinstance(v,ast.Constant) and isinstance(v.value,str) for v in n.args))\nassert pairs==[('J','I'),('K','C'),('W','UU')]\nactive=''.join(a for a in letters if a.upper() not in {x for x,y in pairs});assert len(active)==23 and list(active)==load('results/E218/v1/letters.json')"
assert text.count(old)==1;text=text.replace(old,replacement)
for old,new in [("O/'audit_progress.json'","O/'audit_progress_v2.json'"),("O/'audit_incomplete.json'","O/'audit_incomplete_v2.json'"),("O/'validation.json'","O/'validation_v2.json'"),("O/'summary.json'","O/'summary_v2.json'")]:
    assert old in text;text=text.replace(old,new)
needle="assert not (O/'validation_v2.json').exists()"
assert needle in text
text=text.replace(needle,"amend=load('data/metadata/E237_verifier_amendment_v2.json')\nfor p,h in {**amend['code'],**amend['inputs'],**amend['unchanged_primary_outputs']}.items():assert sha(p)==h\n"+needle)
ast.parse(text);dst.write_text(text,encoding='utf-8')
failedprogress=Path('logs/E237_failed_v1_audit_progress.json');assert not failedprogress.exists();shutil.copyfile('results/E237/v1/audit_progress.json',failedprogress)
scope='experiments/E237_verifier_amendment_v2.md';meta=Path('data/metadata/E237_verifier_amendment_v2.json');assert not meta.exists()
production=[p.as_posix() for p in Path('results/E237/v1/grid').glob('*.json')]+['results/E237/v1/'+p for p in ('long.json','source_book.json','source_emissions.json','source_acceptance.json','source_summary.json','execution.json','fixture_tests.json')]
code=[src.as_posix(),dst.as_posix(),scope,'tools/prepare_E237_verifier_v2_amendment.py']
inputs=['data/metadata/E237_preregistration.json','results/E218/v1/letters.json',failedprogress.as_posix(),'logs/storage_resume_2026_10_03/E237_independent_iid_emission_qualification_v1.log','logs/storage_resume_2026_10_03/E237_independent_iid_emission_qualification_v1_guard.json']
dump(meta,dict(experiment='E237',amendment='verifier_only_v2',frozen_utc=datetime.now(timezone.utc).isoformat(),code={p:sha(p) for p in code},inputs={p:sha(p) for p in inputs},unchanged_primary_outputs={p:sha(p) for p in production},canonical_alphabet_from_AST_replacements=True,no_primary_model_or_gate_change=True,before_full_v2_audit=True))
registration_commit('E237_verifier_v2',code+inputs+[meta.as_posix()],'Register verifier-only canonical alphabet correction; preserve failed audit and primary outputs')
print(dict(status='amendment_registered',unchanged_primary_outputs=len(production)))
