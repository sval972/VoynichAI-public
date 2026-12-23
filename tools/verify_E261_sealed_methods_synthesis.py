from pathlib import Path
import json,re,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import sha,dump,prior_checks
begin=time.perf_counter();O=Path('results/E261/v1');reg=json.loads(Path('data/metadata/E261_preregistration.json').read_text(encoding='utf-8'));assert not (O/'validation.json').exists()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
rows=json.loads((O/'claims.json').read_text(encoding='utf-8'));assert len(rows)==len(reg['claims'])==34;checked=[]
for frozen,saved in zip(reg['claims'],rows):
    assert set(saved)==set(frozen)|{'value','source_sha256'} and all(saved[k]==v for k,v in frozen.items());x=json.loads(Path(frozen['source']).read_text(encoding='utf-8'))
    for key in frozen['path']:x=x[key]
    op=frozen['operation']
    if op=='value':actual=x
    elif op=='length':actual=len(x)
    elif op=='count_true':actual=len([r for r in x if r[frozen['field']] is True])
    elif op=='sum_field':actual=sum(int(r[frozen['field']]) for r in x)
    else:raise AssertionError('unknown frozen operation')
    assert actual==frozen['expected']==saved['value'] and saved['source_sha256']==sha(frozen['source']);checked.append(saved['id'])
table=(O/'claim_table.md').read_text(encoding='utf-8');paper=Path('papers/component_cipher_controls/v0.1');assert table==(paper/'claim_table.md').read_text(encoding='utf-8')
for r in rows:assert f"| {r['id']} | {r['value']} | {r['description']} |" in table
files=[paper/'manuscript.md',paper/'readiness.md',paper/'claim_table.md',Path('reports/E261_COMPONENT_METHODS_SYNTHESIS_REPORT.md')];link_checks=0
for p in files:
    text=p.read_text(encoding='utf-8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
        if target.startswith(('https://','http://')):continue
        assert (p.parent/target.split('#')[0]).resolve().exists(),(str(p),target);link_checks+=1
    if p.name in ('manuscript.md','E261_COMPONENT_METHODS_SYNTHESIS_REPORT.md'):
        for section in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert section in text
m=(paper/'manuscript.md').read_text(encoding='utf-8');required=['unpublished','no Voynich translation','activeE259/E260','not independent','true lengths','finite-deck','not an empirically calibrated','local traps','not global optima','No new full-neighborhood','third-party','external replication','General language-model decipherment','shared','source-faithful','529','18913','18711','5682','5382','300','3443','14251','913','423','3344','116','156','126','109','305','359','171990','1175706','1772','38','114','14exact','16under','411','3840','10of32','11of32','0edits','480','1of7590','prunes10']
for token in required:assert token.lower() in m.lower(),token
assert not any(p.startswith(('results/E259/','results/E260/')) for p in reg['inputs']) and reg['active_E259_E260_outcomes_excluded'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),independently_reconstructed_claims=34,claims_exact=checked,local_link_checks=link_checks,output_hashes={p.as_posix():sha(p) for p in files},frozen_active_outcome_exclusion=True,plain_language_complete=True,narrative_and_required_limitations_checked=True,not_external_peerreview_or_historical_verification=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-begin));print(dict(status='verified',claims=34,links=link_checks))
