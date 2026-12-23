from pathlib import Path
import sys,re,shutil
from datetime import datetime,timezone
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E645_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E645_build_method_freeze.json')['bindings'])
out=Path('results/E645/v1');out.mkdir(parents=True,exist_ok=False);paper=Path('papers/component_cipher_controls/v0.12');paper.mkdir(parents=True,exist_ok=False)
old=load('results/E612/v1/claims.json');assert len(old)==1065;new=[]
for spec in p['claims']:
    v=load(spec['source'])
    for k in spec['path']:v=v[k]
    assert type(v) is int and v==spec['expected'];new.append(dict(**spec,value=v,source_sha256=sha(spec['source'])))
dump(out/'claims.json',old+new);dump(out/'new_claims.json',new);shutil.copyfile('results/E612/v1/claims.json',paper/'inherited_claims_v011.json')
dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),inherited=1065,new=27,claims_sha256=sha(out/'claims.json'),retrospective=True))
t=Path('papers/templates/E645_v012_template.md').read_text(encoding='utf8');assert set(re.findall(r'\{\{(C\d+)\}\}',t))=={r['id'] for r in new}
for r in new:t=t.replace('{{'+r['id']+'}}',str(r['value'])+' ('+r['id']+')')
assert '{{' not in t;(paper/'manuscript.md').write_text(t,encoding='utf8')
table=Path('papers/component_cipher_controls/v0.11/claim_table.md').read_text(encoding='utf8')+''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new)
(paper/'claim_table.md').write_text(table,encoding='utf8');(paper/'readiness.md').write_text('Internal unsubmitted/unpublished draft. Independent editorial audit pending. No external review, novelty or decipherment established.\n',encoding='utf8')
dump(out/'summary.json',dict(status='COMPILED_PENDING_AUDIT',inherited_claims=1065,new_claims=27,total_claims=1092,no_new_experiment=True,published=False))
print(dict(status='COMPILED_V012',new_claims=27))
