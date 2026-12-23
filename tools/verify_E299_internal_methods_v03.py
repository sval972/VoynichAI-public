"""Independent retrospective ledger and document audit; no producer value helper."""
from pathlib import Path
import sys,json,hashlib,re,math,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
R=Path.cwd();O=R/'results/E299/v1';P=R/'papers/component_cipher_controls/v0.3';T=time.perf_counter()
def read(path):return json.loads((R/path).read_text(encoding='utf-8-sig'))
def digest(path):
 with (R/path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E299_preregistration.json');audit=read('data/metadata/E299_audit_registration.json');assert not (O/'validation.json').exists()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256'],**audit['code']}.items():assert digest(p)==h,p
claims=read('results/E299/v1/claims.json');assert len(claims)==len(reg['claims'])==83+reg['new_claims']
assert reg['claims'][:83]==read('data/metadata/E275_preregistration.json')['claims']
assert len({c['id'] for c in claims})==len(claims)
for c,s in zip(reg['claims'],claims):
 assert set(s)==set(c)|{'value','source_sha256'} and all(s[k]==v for k,v in c.items())
 obj=read(c['source'])
 for key in c['path']:obj=obj[key]
 if c['operation']=='value':value=obj
 elif c['operation']=='length':value=len(obj)
 elif c['operation']=='count_true':value=len([r for r in obj if r[c['field']] is True])
 elif c['operation']=='sum_true':
  assert all(type(p)==bool for p in obj.values());value=len([p for p in obj.values() if p])
 else:raise AssertionError(c['operation'])
 assert value==c['expected']==s['value'] and type(value)==type(c['expected'])
 if type(value)==float:assert math.isfinite(value)
 assert s['source_sha256']==digest(c['source'])
frozen=read('results/E299/v1/ledger_frozen_before_manuscript.json');assert frozen['ledger_sha256']==digest('results/E299/v1/claims.json') and frozen['inherited_claims']==83
table=(O/'claim_table.md').read_text(encoding='utf-8');assert table==(P/'claim_table.md').read_text(encoding='utf-8')
for c in claims:assert f'| {c["id"]} | {c["value"]} | {c["description"]} |' in table
files=[P/'manuscript.md',P/'readiness.md',P/'claim_table.md',P/'audit_status.md',R/'reports/E299_INTERNAL_METHODS_V03_REPORT.md'];links=0
for f in files:
 txt=f.read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',txt):
  if target.startswith(('https://','http://')):continue
  path=(f.parent/target.split('#')[0]).resolve();assert path.is_relative_to(R) and path.exists(),(f,target);links+=1
 if f.name in ('manuscript.md','E299_INTERNAL_METHODS_V03_REPORT.md'):
  for tag in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert tag in txt
m=(P/'manuscript.md').read_text(encoding='utf-8')
for phrase in ('Unsubmitted and unpublished','retrospective synthesis','No Voynich translation','one globally exposed development edition','not independent empirical confirmation','not calibrated translation confidence','not a matched causal ablation','same421','full500','infinite','Nonmatching emissions still normalize','no most-probable whole word','best labelled path','not an independently normalized reverse language model','not external replication','Larger-case arithmetic is not independently enumerated','Full resource readiness remains failed','No percentage deciphered','external peer review','source redistribution permissions'):
 assert phrase.lower() in m.lower(),phrase
for literal in ('489/500','171/181','356','363','375','374','368','386/500','389/500','381/500','83','421','692','70,048','8,312','254','24/36','30/36','18,902','11,836','234'):assert literal in m,literal
expected=read('results/E294/v1/summary.json')
for label in ('BACKGROUND_ONLY','OLD100/TOP1/LATENT','EXPANDED1000/TOP1/LATENT','EXPANDED1000/TOP3/UNIFORM','EXPANDED1000/TOP3/LATENT'):
 g=expected['groups'][label];assert g['CHANGED']['records']+g['UNCHANGED']['records']==g['ALL']['records']==500
 assert g['CHANGED']['exact']+g['UNCHANGED']['exact']==g['ALL']['exact'] and g['ALL']['full_CANONICAL']['bits_per_word']=='INFINITE'
 assert g['ALL']['supported']==421 and g['ALL']['truth_outside_positive_candidates']==83
assert sum(expected['predictions'].values())==3 and not expected['predictions']['expanded_TOP1_latent_exact_gain_ge10'] and not expected['predictions']['expanded_TOP3_latent_exact400_changed147_gain5']
for eid in ('E296','E298'):assert not read(f'results/{eid}/v1/summary.json')['joint_resource_pass']
assert reg['known_outcomes_retrospective_editorial_selection'] and reg['internal_unsubmitted_unpublished'] and reg['no_new_corpus_analysis']
for p in ('papers/component_cipher_controls/v0.2/manuscript.md','papers/component_cipher_controls/v0.2/claim_table.md','papers/component_cipher_controls/v0.2/readiness.md'):assert digest(p)==reg['inputs'][p]
prior=prior_checks()
output=dict(status='pass',independently_reconstructed_claims=len(claims),inherited_claims=83,new_claims=reg['new_claims'],local_link_checks=links,all_bindings_types_hashes_exact=True,full_infinite_loss_and_failed_gate_contracts_checked=True,plain_language_complete=True,old_editions_unchanged=True,internal_not_peerreview=True,no_new_corpus_analysis=True,prior_unique_hash_checks=len(prior),output_hashes={f.relative_to(R).as_posix():digest(f.relative_to(R)) for f in files},seconds=time.perf_counter()-T)
(O/'validation.json').write_text(json.dumps(output,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
print(dict(status='PASS',claims=len(claims),links=links))
