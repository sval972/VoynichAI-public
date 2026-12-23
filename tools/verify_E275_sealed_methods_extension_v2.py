"""Independent reconstruction of a retrospective ledger, no producer helpers for values."""
from pathlib import Path
import json,hashlib,re,time,math,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
T=time.perf_counter();R=Path.cwd();O=R/'results/E275/v1';P=R/'papers/component_cipher_controls/v0.2'
def read(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def digest(p):return hashlib.file_digest((R/p).open('rb'),'sha256').hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
reg=read('data/metadata/E275_preregistration.json');assert not (O/'validation_v2.json').exists()
frozen=read('data/metadata/E275_audit_v2_registration.json');assert digest('tools/verify_E275_sealed_methods_extension_v2.py')==frozen['verifier_sha256']
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert digest(p)==h,(p,h)
claims=read('results/E275/v1/claims.json');assert len(claims)==len(reg['claims'])==83
assert reg['original_claims']==34 and reg['new_claims']==49
assert reg['claims'][:34]==read('data/metadata/E261_preregistration.json')['claims']
assert len({r['id'] for r in claims})==83
for c,s in zip(reg['claims'],claims):
    assert set(s)==set(c)|{'value','source_sha256'} and all(s[k]==v for k,v in c.items())
    obj=read(c['source'])
    for key in c['path']:obj=obj[key]
    if c['operation']=='value':value=obj
    elif c['operation']=='length':value=len(obj)
    elif c['operation']=='count_true':value=len([r for r in obj if r[c['field']] is True])
    else:raise AssertionError('Unfrozen operation')
    assert value==c['expected']==s['value'] and type(value)==type(c['expected'])
    if isinstance(value,float):assert math.isfinite(value)
    assert s['source_sha256']==digest(c['source'])
table=(O/'claim_table.md').read_text(encoding='utf-8');assert table==(P/'claim_table.md').read_text(encoding='utf-8')
for c in claims:assert f"| {c['id']} | {c['value']} | {c['description']} |" in table
files=[P/'manuscript.md',P/'readiness.md',P/'claim_table.md',R/'reports/E275_METHODS_EXTENSION_REPORT.md'];links=0
for f in files:
    txt=f.read_text(encoding='utf-8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',txt):
        if target.startswith(('https://','http://')):continue
        assert (f.parent/target.split('#')[0]).resolve().exists(),(f,target);links+=1
    if f.name in ['manuscript.md','E275_METHODS_EXTENSION_REPORT.md']:
        for tag in ['Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:assert tag in txt
m=(P/'manuscript.md').read_text(encoding='utf-8')
for phrase in ['unsubmitted','unpublished','No Voynich translation','external replication','one globally studied development edition','Known actions and training expansions','not the original finite-deck','most probable path need not','no target length','not a pure causal test','not equal-capacity','zero remains','full canonical and RAW losses infinite','answer-informed','not a learned decoder','not automatically subject','not a joint two-word likelihood','not external replication','not tested causes','close this simple neighbor/smoothing grid','sought juniper entry remains unread','they are not a decipherment']:
    assert phrase.lower() in m.lower(),phrase
for literal in ['558','93','66','5382','5682','300','3443','913','14251','16','3215','3840','72','31','59158','21275','21148','12358','127','95','100','67','13','492/500','174/181','318/319','499','14.712211948468562','14.034820060145824','409','86','38','267','six','491/500','379','120','15.139874956623332','14.520061179953718']:assert literal in m,literal
assert reg['outcomes_known_editorial_not_predictive'] and reg['internal_unpublished']
# Independent checks that the displayed central strata and fallback denominators are compatible.
by={c['id']:c['value'] for c in claims}
allword=read('results/E272/v1/summary.json')['groups']['OPPORTUNITY_POSITION']['LEX90_M2_10']
assert allword['CHANGED']['records']+allword['UNCHANGED']['records']==allword['ALL']['records']==500
assert allword['CHANGED']['exact']+allword['UNCHANGED']['exact']==allword['ALL']['exact']==492
ctx=read('results/E274/v1/summary.json');assert sum(ctx['context_status_counts'].values())==500
assert ctx['groups']['ALL']['exact']==491 and not any(ctx['predictions'].values())
assert allword['ALL']['full_canonical_loss_infinite'] and allword['ALL']['full_RAW_loss_infinite'] and allword['ALL']['supported']==499
assert digest('papers/component_cipher_controls/v0.1/manuscript.md')==reg['inputs']['papers/component_cipher_controls/v0.1/manuscript.md']
prior=prior_checks()
save(O/'validation_v2.json',dict(status='pass',verifier_sha256=digest('tools/verify_E275_sealed_methods_extension_v2.py'),independently_reconstructed_claims=83,original_claims_preserved=34,new_claims=49,local_link_checks=links,all_bindings_and_hashes_exact=True,strata_fallback_and_infinite_loss_contracts_checked=True,plain_language_complete=True,old_edition_unchanged=True,internal_not_external_peerreview=True,no_new_corpus_analysis=True,prior_unique_hash_checks=len(prior),output_hashes={f.relative_to(R).as_posix():digest(f.relative_to(R)) for f in files},seconds=time.perf_counter()-T))
print(dict(status='verified',claims=83,links=links))
