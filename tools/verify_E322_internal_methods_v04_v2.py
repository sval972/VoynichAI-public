from pathlib import Path
import sys,json,hashlib,re,time,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import prior_checks
from tools.research_checkpoint_helpers import check_guard
from tools.E322_readable_prose import spacing
T=time.perf_counter();root=Path.cwd();R=root/'results/E322/v1';P=root/'papers/component_cipher_controls/v0.4'
def read(path):return json.loads((root/path).read_text(encoding='utf-8-sig'))
def digest(path):
 with (root/path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E322_preregistration.json');repair=read('data/metadata/E322_editorial_repair_v2.json');
for p,h in repair['code'].items():assert digest(p)==h,p
for p,h in repair['outputs_before_repair'].items():assert digest('results/E322/v1/original_editorial_v1/'+Path(p).name)==h,p
assert check_guard('E322_internal_methods_v04_build_v1')['worker_returncode']==0
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert digest(p)==h,p
claims=read('results/E322/v1/claims.json');assert len(claims)==len(reg['claims'])==193+reg['new_claims'] and reg['claims'][:193]==read('data/metadata/E299_preregistration.json')['claims'];assert len({c['id'] for c in claims})==len(claims)
for frozen,actual in zip(reg['claims'],claims):
 assert set(actual)==set(frozen)|{'value','source_sha256'} and all(actual[k]==v for k,v in frozen.items());value=read(frozen['source'])
 for component in frozen['path']:value=value[component]
 op=frozen['operation']
 if op=='length':value=len(value)
 elif op=='count_true':value=len([r for r in value if r[frozen['field']] is True])
 elif op=='sum_true':value=len([p for p in value.values() if p is True])
 else:assert op=='value'
 assert value==frozen['expected']==actual['value'] and type(value)==type(frozen['expected']);assert actual['source_sha256']==digest(frozen['source'])
 if type(value)==float:assert math.isfinite(value)
ledger=read('results/E322/v1/ledger_frozen_before_manuscript.json');assert ledger['claims']==len(claims) and ledger['inherited_claims']==193 and ledger['ledger_sha256']==digest('results/E322/v1/claims.json');table=(P/'claim_table.md').read_text(encoding='utf-8');assert table==(R/'claim_table.md').read_text(encoding='utf-8')
for c in claims:assert f'| {c["id"]} | {c["value"]} | {c["description"]} |' in table
m=(P/'manuscript.md').read_text(encoding='utf-8')
for phrase in ('Unsubmitted and unpublished','Retrospective synthesis','All193earlier bindings','No Voynich translation','globally exposed development edition','not fresh independent confirmation','not calibrated translationconfidence','ALLavailable spellingrule','SUM_paths','ONLYan upperbound','not zeroprobability','raw/canonical','atmost2bits for the ENTIREheldoutdataset','no wordaccuracy','originalE321worker exceeds','not an unchanged-budget algorithmicrescue','source redistribution permissions','external peer review'):
 assert spacing(phrase).lower().replace(' ','') in m.lower().replace(' ',''),phrase
assert read('results/E321/v1/summary.json')['joint_evaluation_pass'] is False and read('results/E321/v1/summary.json')['complete_mixtures']==33;v=read('results/E323/v1/summary.json');assert ('**PASS**' if v['joint_evaluation_pass'] else '**FAIL**') in m
for name in ('manuscript.md','claim_table.md','readiness.md','audit_status.md'):assert digest('papers/component_cipher_controls/v0.3/'+name)==reg['inputs']['papers/component_cipher_controls/v0.3/'+name]
(P/'audit_status.md').write_text('PASS independent exactclaim/document audit; '+str(len(claims))+'bindings,193inherited. [Validation](../../../results/E322/v1/validation.json). Internal/unsubmitted/unpublished; not externalreplication/peerreview/noveltyassessment/decipherment.\n',encoding='utf-8');files=list(P.glob('*.md'))+[root/'reports/E322_INTERNAL_METHODS_V04_REPORT.md'];links=0
for f in files:
 text=f.read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
  if target.startswith(('https://','http://')):continue
  path=(f.parent/target.split('#')[0]).resolve();assert path.is_relative_to(root) and (path.exists() or path==R/'validation.json'),(f,target);links+=1
 if f.name in ('manuscript.md','E322_INTERNAL_METHODS_V04_REPORT.md'):
  for marker in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert marker in text
assert reg['known_outcomes_retrospective_editorial_selection'] and reg['no_new_corpus_analysis'] and reg['internal_unsubmitted_unpublished'];prior=prior_checks();out=dict(status='pass',claims=len(claims),inherited_claims=193,new_claims=reg['new_claims'],local_link_checks=links,old_editions_and_claims_unchanged=True,failed_budget_and_extra_continuation_preserved=True,plain_language_complete=True,no_new_corpus_analysis_or_external_peerreview=True,prior_unique_hash_checks=len(prior),seconds=time.perf_counter()-T,output_hashes={f.relative_to(root).as_posix():digest(f.relative_to(root)) for f in files});out.update(first_failed_audit_and_original_drafts_preserved=True,editorial_repair_only_scientific_values_unchanged=True)
(R/'validation.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(dict(status='pass',claims=len(claims),links=links))

assert (R/'validation.json').exists()
