from pathlib import Path
import sys,json,hashlib,re,time,math
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import prior_checks
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();root=Path.cwd();R=root/'results/E335/v1';P=root/'papers/component_cipher_controls/v0.5'
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
 with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E335_preregistration.json');check_guard('E335_internal_methods_v05_build_v1')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert digest(p)==h,p
claims=read('results/E335/v1/claims.json');old=read('data/metadata/E322_preregistration.json')['claims'];assert reg['claims'][:237]==old and len(old)==237 and len(claims)==237+reg['new_claims'];assert len({c['id'] for c in claims})==len(claims)
for frozen,actual in zip(reg['claims'],claims):
 assert set(actual)==set(frozen)|{'value','source_sha256'} and all(actual[k]==v for k,v in frozen.items());obj=read(frozen['source'])
 def at(path):
  z=obj
  for k in path:z=z[k]
  return z
 op=frozen['operation'];value=at(frozen['path'])
 if op=='length':value=len(value)
 elif op=='count_true':value=len([r for r in value if r[frozen['field']] is True])
 elif op=='sum_true':value=len([x for x in value.values() if x is True])
 elif op=='sum_paths':value=sum(at(p) for p in frozen['paths'])
 elif op=='difference_paths':value=at(frozen['paths'][0])-at(frozen['paths'][1])
 else:assert op=='value'
 assert value==frozen['expected']==actual['value'] and type(value)==type(frozen['expected']);assert actual['source_sha256']==digest(frozen['source'])
 if type(value)==float:assert math.isfinite(value)
table=(P/'claim_table.md').read_text(encoding='utf-8');assert table==(R/'claim_table.md').read_text(encoding='utf-8')
for c in claims:assert f'| {c["id"]} | {c["value"]} | {c["description"]} |' in table
ledger=read('results/E335/v1/ledger_frozen_before_manuscript.json');assert ledger['inherited_claims']==237 and ledger['claims']==len(claims) and ledger['ledger_sha256']==digest('results/E335/v1/claims.json')
m=(P/'manuscript.md').read_text(encoding='utf-8');bindings={r['id']:r for r in claims};numeric_displays=0
for value,cid in re.findall(r'([^\s|]+) \((C\d+)\)',m):
 r=bindings[cid];v=r['value']
 if isinstance(v,(dict,list)):continue
 if isinstance(v,float):assert value==f'{v:.6f}'
 else:assert value==str(v)
 numeric_displays+=1
from fractions import Fraction as F
cap=next(r for r in claims if r.get('key')=='E341_maximum512power_ceiling');f=F(*cap['value']);assert f'{f.numerator}/{f.denominator}, displayed as {100*float(f):.6f}% ({cap["id"]})' in m
for phrase in ('Unsubmitted and unpublished','Retrospective synthesis','All 237 earlier claim definitions','No language, cipher family','candidate-specific proper normalization','whole-sequence','not a blanket word-accuracy cap','single-stream false-refusal','need not be a martingale','not fresh confirmation','never removed from the overall denominator','One strong-change case also remains unrefused','All three retain the close-change misses','anticipated stronger statement failed','not measured power','all fixed arms and both weightings','shrink but remain positive','not a qualified likelihood estimator','not external replication or peer review','minimum-edit alignment heuristic','five-fold readiness','No smoothing, mapping or higher-order grid','figures and hand assignments were not independently replicated','No decipherment percentage'):
 if phrase=='not a qualified likelihood estimator':assert 'does not make that fitting rule a likelihood estimator' in m
 else:assert phrase.lower() in m.lower(),phrase
assert read('results/E327/v1/summary.json')['joint_refusal_control_pass'] is False and read('results/E329/v1/summary.json')['joint_readiness_pass'] is False and read('results/E341/v1/validation.json')['joint_ceiling_diagnostic_pass'] is False
for p,h in reg['inputs'].items():
 if p.startswith('papers/component_cipher_controls/v0.'):assert digest(p)==h
(P/'audit_status.md').write_text(f'PASS independent exact claim/document audit: {len(claims)} bindings, 237 inherited unchanged. [Validation](../../../results/E335/v1/validation.json). Internal, unsubmitted and unpublished; not external replication, novelty assessment, peer review or decipherment.\n',encoding='utf-8')
files=list(P.glob('*.md'))+[root/'reports/E335_INTERNAL_METHODS_V05_REPORT.md'];links=0
for p in files:
 text=p.read_text(encoding='utf-8')
 for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
  if target.startswith(('http://','https://')):continue
  path=(p.parent/target.split('#')[0]).resolve();assert path.is_relative_to(root) and (path.exists() or path==R/'validation.json'),(p,target);links+=1
 if p.name in ('manuscript.md','E335_INTERNAL_METHODS_V05_REPORT.md'):
  for marker in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert marker in text
  for bad in ('all237','nativecalibration','sourcekey','wordprobabilities','classconfidence'):assert bad not in text.lower()
assert reg['known_outcomes_retrospective_editorial_selection'] and reg['no_new_corpus_analysis'] and reg['internal_unsubmitted_unpublished'];numerical=time.perf_counter()-T;assert numerical<=300;prior=prior_checks()
out=dict(status='pass',claims=len(claims),inherited_claims=237,new_claims=reg['new_claims'],local_link_checks=links,numeric_prose_display_checks=numeric_displays,old_editions_and_claims_unchanged=True,all_negative_failures_close_denominators_and_strong_miss_retained=True,plain_language_complete=True,no_new_corpus_analysis_or_external_peerreview=True,prior_unique_hash_checks=len(prior),numerical_seconds=numerical,total_seconds=time.perf_counter()-T,output_hashes={p.relative_to(root).as_posix():digest(p.relative_to(root)) for p in files});(R/'validation.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(dict(status='pass',claims=len(claims),links=links))
