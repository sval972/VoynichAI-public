from pathlib import Path
from datetime import datetime,timezone
import sys,re,shutil
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
cfg=load('data/metadata/E706_preregistration.json')
verify_bindings(cfg['bindings']);verify_bindings(load('data/metadata/E706_build_code_freeze.json')['bindings'])
out=Path('results/E706/v1');out.mkdir(parents=True,exist_ok=False)
paper=Path('papers/component_cipher_controls/v0.14');paper.mkdir(parents=True,exist_ok=False)
old=load('results/E691/v1/claims.json');new=[]
for spec in cfg['claims']:
    obj=load(spec['source'])
    if spec['context']:
        assert all(obj[spec['path'][0]][k]==v for k,v in spec['context'].items())
    value=obj
    for k in spec['path']:value=value[k]
    if spec['operation']=='integer_string':assert re.fullmatch(r'\d+',value);value=int(value)
    assert type(value) is int and value==spec['expected']
    new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
assert len(old)==cfg['inherited_claims'] and len(new)==cfg['new_claims']
dump(out/'claims.json',old+new);dump(out/'new_claims.json',new)
shutil.copyfile('results/E691/v1/claims.json',paper/'inherited_claims_v013.json')
shutil.copyfile('papers/component_cipher_controls/v0.13/derived_displays.json',paper/'derived_displays.json')
dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),claims_sha256=sha(out/'claims.json'),retrospective=True))
t=Path('papers/templates/E706_v014_template.md').read_text(encoding='utf8')
assert set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',t))=={r['label'] for r in new}
for r in new:t=t.replace('{{'+r['label']+'}}',format(r['value'],',')+' ('+r['id']+')')
assert '{{' not in t;(paper/'manuscript.md').write_text(t,encoding='utf8')
prefix=Path('papers/component_cipher_controls/v0.13/claim_table.md').read_bytes()
extra='\n\n### v0.14 additions\n\n'
extra+=''.join('| '+r['id']+' | '+str(r['value'])+' | '+r['description']+' | ['+r['source']+'](../../../'+r['source']+') |\n' for r in new)
(paper/'claim_table.md').write_bytes(prefix+extra.encode('utf8'))
dump(out/'summary.json',dict(status='COMPILED_PENDING_AUDIT',inherited_claims=len(old),new_claims=len(new),total_claims=len(old+new),published=False,no_new_experiment=True))
print(dict(compiled=True,inherited=len(old),new=len(new),total=len(old+new)))
