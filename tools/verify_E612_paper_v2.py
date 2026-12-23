from pathlib import Path
import sys,re,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E612_preregistration.json','data/metadata/E612_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E612_INTERNAL_V011_BUILD');p=load('data/metadata/E612_preregistration.json');out=Path('results/E612/v1');paper=Path('papers/component_cipher_controls/v0.11');old=load('results/E538/v1/claims.json');claims=load(out/'claims.json');new=load(out/'new_claims.json');assert len(old)==1039 and claims[:1039]==old and claims[1039:]==new and len(new)==26;assert (paper/'inherited_claims_v010.json').read_bytes()==Path('results/E538/v1/claims.json').read_bytes()
for spec,row in zip(p['claims'],new):
    value=json.loads(Path(spec['source']).read_text(encoding='utf-8-sig'))
    for key in spec['path']:value=value[key]
    assert type(value) is int and value==spec['expected'] and row==dict(**spec,value=value,source_sha256=hashlib.sha256(Path(spec['source']).read_bytes()).hexdigest())
m=(paper/'manuscript.md').read_text(encoding='utf8');by={r['id']:r for r in new};displays=re.findall(r'([^\s|]+) \((C\d+)\)',m);assert {cid for display,cid in displays}==set(by)
for display,cid in displays:assert display==str(by[cid]['value'])
assert (paper/'claim_table.md').read_text(encoding='utf8').startswith(Path('papers/component_cipher_controls/v0.10/claim_table.md').read_text(encoding='utf8'))
for phrase in ['Unsubmitted and unpublished','all1039 inherited claim definitions','No manuscript language','not a sentence','not independent samples','not the language','resource-censored','not new held-out confirmation','retains','unrestricted','lower bound','not estimates','without a novelty assertion','finite-delay','not a new cipher result','No native finite-delay test','Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**','External replication']:
    assert phrase.lower() in m.lower(),phrase
links=0
for path in paper.glob('*.md'):
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',path.read_text(encoding='utf8')):
        if target.startswith(('https://','http://')):continue
        dest=(path.parent/target.split('#')[0]).resolve();assert dest.is_relative_to(Path.cwd()) and dest.exists(),target;links+=1
assert load('results/E605/retention_validation.json')['status'].startswith('pass') and load('results/E607/retention_validation.json')['all_complete'];dump(out/'independent_internal_v011_audit.json',dict(status='pass_internal_v011_exact_claims_inheritance_and_scope',P1=True,P2=True,P3=True,P4=True,P5=True,inherited_claims=1039,new_claims=26,numeric_displays=len(displays),local_links=links,no_new_experiment=True,no_native_or_source_image_views=True,plain_language_complete=True,current_uncompleted_native_runs_excluded=True,external_review=False,published=False,native_decipherment=False));(paper/'readiness_audited.md').write_text('PASS internal26newclaims/displays and1039inherited definitions unchanged; exact source hashes/values, local links, scope and plain-language checks pass. Original pending readiness preserved. Internal/unsubmitted/unpublished; no external replication, novelty or decipherment claim.\n',encoding='utf8');print(dict(status='AUDITED_V011',claims=26,inherited=1039))
