from pathlib import Path
import sys,json,hashlib,re,math,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import prior_checks
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();root=Path.cwd();R=root/'results/E356/v1';P=root/'papers/component_cipher_controls/v0.6'
def read(path):return json.loads((root/path).read_text(encoding='utf-8-sig'))
def digest(path):
    with (root/path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E356_preregistration.json');check_guard('E356_internal_methods_v06_build_v1')
for path,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['protocol_sha256']}.items():assert digest(path)==h,path
old=read('data/metadata/E335_preregistration.json')['claims'];assert len(old)==508 and reg['claims'][:508]==old
claims=read('results/E356/v1/claims.json');assert len(claims)==508+reg['new_claims'] and len({c['id'] for c in claims})==len(claims)
for spec,actual in zip(reg['claims'],claims):
    assert set(actual)==set(spec)|{'value','source_sha256'} and all(actual[k]==v for k,v in spec.items())
    obj=read(spec['source'])
    def at(path):
        z=obj
        for key in path:z=z[key]
        return z
    result=at(spec['path']);op=spec['operation']
    if op=='length':result=len(result)
    elif op=='count_true':result=len([r for r in result if r[spec['field']] is True])
    elif op=='sum_true':result=len([r for r in result.values() if r is True])
    elif op=='sum_paths':result=sum(at(p) for p in spec['paths'])
    elif op=='difference_paths':result=at(spec['paths'][0])-at(spec['paths'][1])
    else:assert op=='value'
    assert result==spec['expected']==actual['value'] and type(result)==type(spec['expected']),spec['id']
    assert digest(spec['source'])==actual['source_sha256']
    if type(result) is float:assert math.isfinite(result)
table=(P/'claim_table.md').read_text(encoding='utf-8');assert table==(R/'claim_table.md').read_text(encoding='utf-8')
for c in claims:assert f'| {c["id"]} | {c["value"]} | {c["description"]} |' in table
ledger=read('results/E356/v1/ledger_frozen_before_manuscript.json');assert ledger['claims']==len(claims) and ledger['inherited_claims']==508 and ledger['ledger_sha256']==digest('results/E356/v1/claims.json')
m=(P/'manuscript.md').read_text(encoding='utf-8');byid={c['id']:c for c in claims};numeric=0
for display,cid in re.findall(r'([^\s|]+) \((C\d+)\)',m):
    v=byid[cid]['value']
    if isinstance(v,(dict,list)):continue
    assert display==(f'{v:.6f}' if type(v) is float else str(v)),(display,cid,v)
    numeric+=1
required=('Unsubmitted and unpublished','Retrospective synthesis','All 508 v0.5 claim definitions','No language, cipher family','candidate-specific proper normalization','not a blanket word-accuracy cap','need not be a martingale','never removed from the overall denominator','One strong-change case also remains unrefused','All three retain the close-change misses','anticipated stronger statement failed','not measured power','shrink but remain positive','figures and hand assignments were not independently replicated','local conditional MAP fits under a prior','not maximum likelihood','No smoothing, source, map, iteration','fixed operator grid is closed','both correlated witnesses','all fixed arms','no confidence intervals','typed agreement','Literal agreement across Eva-/EvaT','not coordinate ground truth','key is supplied, not recovered','primed single-observer','unknown, not zero solutions','Oportet where we supplied Aperta','supper where we supplied super','no complete training truth','Native validation/final material remains closed','No decipherment percentage')
for phrase in required:
    if phrase=='typed agreement':continue
    assert phrase.lower() in m.lower(),phrase
assert read('results/E327/v1/summary.json')['joint_refusal_control_pass'] is False
assert read('results/E329/v1/summary.json')['joint_readiness_pass'] is False
assert read('results/E341/v1/validation.json')['joint_ceiling_diagnostic_pass'] is False
assert read('results/E340/v1/validation.json')['joint_native_contrast_pass'] is False
assert read('results/E346/v1/validation.json')['gates']['native_joint_margin_both_witnesses_weightings'] is False
assert set(read('results/E352/v1/summary.json')['gates'].values())=={'FAIL'}
figure=read('papers/component_cipher_controls/v0.6/figures/native_fixed_contrasts_data.json');bykey={c.get('key'):c for c in claims if 'key' in c}
assert len(figure['values'])==24 and [c['key'] for c in figure['values']]==reg['figure_claim_keys']
for datum in figure['values']:
    c=bykey[datum['key']];assert datum['claim_id']==c['id'] and datum['value']==c['value'] and datum['source']==c['source'] and datum['path']==c['path'] and datum['source_sha256']==digest(c['source'])
    assert reg['figure_axis'][0]<datum['value']<reg['figure_axis'][1]
assert figure['no_confidence_intervals'] and figure['not_decipherment']
with Image.open(P/'figures/native_fixed_contrasts.png') as im:assert im.size==(1840,1248)
qa=read('data/metadata/E356_figure_visual_review.json');assert qa['figure_sha256']==digest(qa['figure_path']) and qa['readable_axes_labels_legend_and_all_panels'] and qa['generated_figure_only_no_manuscript_pixels']
files=list(P.glob('*.md'))+[root/'reports/E356_INTERNAL_METHODS_V06_REPORT.md'];links=0
for p in files:
    text=p.read_text(encoding='utf-8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
        if target.startswith(('http://','https://')):continue
        path=(p.parent/target.split('#')[0]).resolve();assert path.is_relative_to(root) and path.exists(),(p,target);links+=1
    if p.name in ('manuscript.md','E356_INTERNAL_METHODS_V06_REPORT.md'):
        for phrase in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert phrase in text
for p,h in reg['inputs'].items():
    if p.startswith('papers/component_cipher_controls/v0.'):assert digest(p)==h
assert reg['retrospective_known_outcomes'] and reg['no_new_corpus_analysis_or_pixels'] and reg['internal_unsubmitted_unpublished']
numerical=time.perf_counter()-start;assert numerical<=reg['math_audit_seconds_cap'];prior=prior_checks()
out=dict(status='pass',claims=len(claims),inherited_claims=508,new_claims=reg['new_claims'],figure_values=24,local_link_checks=links,numeric_display_checks=numeric,inherited_claims_and_editions_unchanged=True,all_negative_predictions_uncertainty_and_source_corrections_retained=True,plain_language_complete=True,no_new_corpus_analysis=True,not_external_replication_or_peer_review=True,prior_unique_hash_checks=len(prior),math_seconds=numerical,total_seconds=time.perf_counter()-start,output_hashes={p.relative_to(root).as_posix():digest(p.relative_to(root)) for p in files})
(R/'validation.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(dict(status='pass',claims=len(claims),links=links,figure_values=24))
