from pathlib import Path
import sys,re,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','build_method_freeze','output_freeze']:verify_bindings(load('data/metadata/E645_'+n+'.json')['bindings'])
check_guard('E645_INTERNAL_V012_BUILD');p=load('data/metadata/E645_preregistration.json');out=Path('results/E645/v1');paper=Path('papers/component_cipher_controls/v0.12');old=load('results/E612/v1/claims.json');allc=load(out/'claims.json');new=load(out/'new_claims.json')
assert len(old)==1065 and allc[:1065]==old and allc[1065:]==new and len(new)==27
assert (paper/'inherited_claims_v011.json').read_bytes()==Path('results/E612/v1/claims.json').read_bytes()
for spec,row in zip(p['claims'],new):
    v=json.loads(Path(spec['source']).read_text(encoding='utf-8-sig'))
    for k in spec['path']:v=v[k]
    assert type(v) is int and v==spec['expected'] and row==dict(**spec,value=v,source_sha256=hashlib.sha256(Path(spec['source']).read_bytes()).hexdigest())
m=(paper/'manuscript.md').read_text(encoding='utf8');by={r['id']:r for r in new};displays=re.findall(r'(?<![0-9])([0-9]+) \((C\d+)\)',m)
assert {cid for display,cid in displays}==set(by)
for display,cid in displays:assert display==str(by[cid]['value'])
assert (paper/'claim_table.md').read_text(encoding='utf8').startswith(Path('papers/component_cipher_controls/v0.11/claim_table.md').read_text(encoding='utf8'))
for phrase in ['Unsubmitted and unpublished','1,065 inherited claim definitions','No manuscript language','not a sentence','not whole-family negatives','not a probability','unused padding','not a pure backend-speed comparison','outside the storage wrapper','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','External replication']:
    assert phrase.lower() in ' '.join(m.lower().split()),phrase
links=0
for path in paper.glob('*.md'):
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if target.startswith(('https://','http://')):continue
        dest=(path.parent/target.split('#')[0]).resolve();assert dest.is_relative_to(Path.cwd()) and dest.exists(),target;links+=1
dump(out/'independent_internal_v012_audit.json',dict(status='pass_exact_new_claims_and_inherited_definitions',all_complete=True,inherited_claims=1065,new_claims=27,numeric_displays=len(displays),local_links=links,plain_language_complete=True,retrospective=True,published=False,external_review=False,no_decipherment=True))
(paper/'readiness_audited.md').write_text('PASS internal source-bound claims, numeric displays, unchanged inherited definitions, links and scope. Original pending readiness preserved. Unsubmitted/unpublished; novelty, rights, human authorship/responsibility and external replication unresolved.\n',encoding='utf8');print(dict(status='AUDITED_V012',new_claims=27,links=links))
