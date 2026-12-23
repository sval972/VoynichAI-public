from pathlib import Path
from datetime import datetime,timezone
import sys,shutil,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E612_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E612/v1');paper=Path('papers/component_cipher_controls/v0.11');out.mkdir(parents=True,exist_ok=False);paper.mkdir(parents=True,exist_ok=False);old=load('results/E538/v1/claims.json');assert len(old)==p['inherited_claims']==1039;new=[]
for spec in p['claims']:
    value=load(spec['source'])
    for key in spec['path']:value=value[key]
    assert spec['operation']=='value' and type(value) is int and value==spec['expected'];new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
assert len(new)==p['new_claims']==26;dump(out/'claims.json',old+new);dump(out/'new_claims.json',new);shutil.copyfile('results/E538/v1/claims.json',paper/'inherited_claims_v010.json');dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),inherited=1039,new=len(new),claims_sha256=sha(out/'claims.json'),retrospective=True,no_new_experiment=True));text=Path('papers/templates/E612_v011_template.md').read_text(encoding='utf8');assert set(re.findall(r'\{\{(C\d+)\}\}',text))=={r['id'] for r in new}
for row in new:text=text.replace('{{'+row['id']+'}}',str(row['value'])+' ('+row['id']+')')
assert '{{' not in text;(paper/'manuscript.md').write_text(text,encoding='utf8');table=Path('papers/component_cipher_controls/v0.10/claim_table.md').read_text(encoding='utf8')+''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new);(paper/'claim_table.md').write_text(table,encoding='utf8');(paper/'readiness.md').write_text('Internal retrospective draft; source-bound claim ledger compiled. Independent editorial audit pending. Unsubmitted/unpublished; no manuscript language or decipherment, no external review or novelty claim. Current uncompleted native runs excluded.\n',encoding='utf8');dump(out/'summary.json',dict(status='COMPILED_PENDING_INDEPENDENT_EDITORIAL_AUDIT',inherited_claims=1039,new_claims=26,empirical_claims=1065,new_native_or_source_views=0,new_experiment=False,published=False));print(dict(status='COMPILED_V011',new_claims=26,inherited=1039))
