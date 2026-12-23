from pathlib import Path
from datetime import datetime,timezone
import sys,re,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/E691_preregistration.json');verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E691_build_code_freeze.json')['bindings']);out=Path('results/E691/v1');out.mkdir(parents=True,exist_ok=False);paper=Path('papers/component_cipher_controls/v0.13');paper.mkdir(parents=True,exist_ok=False);old=load('results/E645/v1/claims.json');assert len(old)==1092;new=[]
for spec in cfg['claims']:
    value=load(spec['source'])
    for key in spec['path']:value=value[key]
    assert type(value) is int and value==spec['expected'];new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
dump(out/'claims.json',old+new);dump(out/'new_claims.json',new);dump(out/'derived_displays.json',cfg['derived_displays']);shutil.copyfile('results/E645/v1/claims.json',paper/'inherited_claims_v012.json');dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),inherited=1092,new=47,claims_sha256=sha(out/'claims.json'),retrospective=True));template=Path('papers/templates/E691_v013_template.md').read_text(encoding='utf8');assert set(re.findall(r'\{\{(C\d+)\}\}',template))=={r['id'] for r in new};assert set(re.findall(r'\{\{(D\d+)\}\}',template))=={r['id'] for r in cfg['derived_displays']}
for r in new:template=template.replace('{{'+r['id']+'}}',format(r['value'],',')+' ('+r['id']+')')
for r in cfg['derived_displays']:template=template.replace('{{'+r['id']+'}}',r['display']+'% ('+r['id']+')')
assert '{{' not in template;(paper/'manuscript.md').write_text(template,encoding='utf8');oldtable=Path('papers/component_cipher_controls/v0.12/claim_table.md').read_text(encoding='utf8');table=oldtable+''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new);(paper/'claim_table.md').write_text(table,encoding='utf8');(paper/'derived_displays.json').write_bytes((out/'derived_displays.json').read_bytes());(paper/'readiness.md').write_text('Internal unsubmitted/unpublished addendum. Source/number/scope audit pending. No external replication, novelty finding, source redistribution clearance or decipherment. Human authorship/responsibility and review remain unresolved.\n',encoding='utf8');dump(out/'summary.json',dict(status='COMPILED_PENDING_AUDIT',inherited_claims=1092,new_claims=47,total_claims=1139,derived_percentages=4,no_new_experiment=True,published=False));print(dict(status='COMPILED_V013',claims=1139,new_claims=47))
