from pathlib import Path
from datetime import datetime,timezone
import sys,shutil,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
reg=load('data/metadata/E750_preregistration.json');verify_bindings(reg['bindings']);verify_bindings(load('data/metadata/E750_build_code_freeze.json')['bindings']);old=load('results/E742/v1/claims.json');assert len(old)==1251
out=Path('results/E750/v1');paper=Path('papers/component_cipher_controls/v0.16');assert not out.exists() and not paper.exists();out.mkdir(parents=True);paper.mkdir(parents=True);new=[]
for spec in reg['claims']:
    value=load(spec['source'])
    for part in spec['path']:value=value[part]
    if spec['operation']=='integer_string':assert isinstance(value,str) and re.fullmatch('[0-9]+',value);value=int(value)
    assert type(value) is int and value==spec['expected'];new.append(dict(**spec,value=value,source_sha256=sha(spec['source'])))
dump(out/'claims.json',old+new);dump(out/'new_claims.json',new);dump(out/'ledger_bound_before_prose.json',dict(utc=datetime.now(timezone.utc).isoformat(),ledger_sha256=sha(out/'claims.json'),inherited=1251,new=len(new)))
for path in Path('papers/component_cipher_controls/v0.15').iterdir():
    if path.is_file() and path.name not in ('manuscript.md','claim_table.md','readiness_audited.md'):shutil.copyfile(path,paper/path.name)
shutil.copyfile('papers/component_cipher_controls/v0.15/manuscript.md',paper/'earlier_addendum_v015.md');shutil.copyfile('results/E742/v1/claims.json',paper/'inherited_claims_v015.json')
template=Path('papers/templates/E750_v016_template.md').read_text(encoding='utf8');assert set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',template))=={s['label'] for s in new}
for spec in new:template=template.replace('{{'+spec['label']+'}}',format(spec['value'],',')+' ('+spec['id']+')')
assert '{{' not in template;(paper/'manuscript.md').write_text(template,encoding='utf8')
prefix=Path('papers/component_cipher_controls/v0.15/claim_table.md').read_bytes();extra='\n\n### v0.16 additions\n\n| Claim | Value | Scope | Frozen source |\n|---|---:|---|---|\n'+''.join('| '+s['id']+' | '+str(s['value'])+' | '+s['description']+' | ['+s['source']+'](../../../'+s['source']+') |\n' for s in new);(paper/'claim_table.md').write_bytes(prefix+extra.encode('utf8'))
(paper/'readiness_pending.md').write_text('Internal retrospective addendum pending independent claim/context/preservation audit. Not submitted or publication-ready.\n',encoding='utf8')
dump(out/'summary.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='BUILT_PENDING_AUDIT',inherited_claims=1251,new_claims=len(new),total_claims=len(old+new),new_numeric_display_instances=len(re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',template)),new_figure=False,new_experiment=False,new_corpus_reads=False,published=False));print(dict(total_claims=len(old+new),new_claims=len(new)))
