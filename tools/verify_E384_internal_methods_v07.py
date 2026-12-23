from pathlib import Path
import sys,json,hashlib,re,math,time
from PIL import Image
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.research_checkpoint_helpers import check_guard
start=time.perf_counter();root=Path.cwd();R=root/'results/E384/v1';P=root/'papers/component_cipher_controls/v0.7'
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def digest(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E384_preregistration.json');check_guard('E384_internal_methods_v07_build_v1')
for p,h in reg['bindings'].items():assert digest(p)==h,p
old=read('data/metadata/E356_preregistration.json')['claims'];assert len(old)==746 and reg['claims'][:746]==old
claims=read('results/E384/v1/claims.json');assert len(claims)==746+reg['new_claims'] and len({c['id'] for c in claims})==len(claims)
for spec,actual in zip(reg['claims'],claims):
    assert set(actual)==set(spec)|{'value','source_sha256'} and all(actual[k]==v for k,v in spec.items())
    obj=read(spec['source'])
    def at(path):
        z=obj
        for k in path:z=z[k]
        return z
    value=at(spec['path']);op=spec['operation']
    if op=='length':value=len(value)
    elif op=='count_true':value=len([r for r in value if r[spec['field']] is True])
    elif op=='sum_true':value=len([r for r in value.values() if r is True])
    elif op=='sum_paths':value=sum(at(p) for p in spec['paths'])
    elif op=='difference_paths':value=at(spec['paths'][0])-at(spec['paths'][1])
    else:assert op=='value'
    assert value==spec['expected']==actual['value'] and type(value)==type(spec['expected']),spec['id']
    assert digest(spec['source'])==actual['source_sha256']
    if type(value) is float:assert math.isfinite(value)
table=(P/'claim_table.md').read_text(encoding='utf8');assert table==(R/'claim_table.md').read_text(encoding='utf8')
for c in claims:assert '| '+c['id']+' | '+str(c['value'])+' | '+c['description']+' |' in table
freeze=read('results/E384/v1/ledger_frozen_before_manuscript.json');assert freeze['claims']==len(claims) and freeze['inherited_claims']==746 and freeze['sha256']==digest('results/E384/v1/claims.json')
m=(P/'manuscript.md').read_text(encoding='utf8');byid={c['id']:c for c in claims};bykey={c.get('key'):c for c in claims if c.get('key')};displays=0
for display,cid in re.findall(r'([^\s|]+) \((C\d+)\)',m):
    assert cid in byid
    v=byid[cid]['value']
    if isinstance(v,(dict,list)):continue
    assert display==(f'{v:.6f}' if type(v) is float else str(v)),(display,cid,v);displays+=1
oldtext=(root/'papers/component_cipher_controls/v0.6/manuscript.md').read_text(encoding='utf8');body='## 1.'+oldtext.split('## 1.',1)[1].split('## 8. Research decision and limits',1)[0];assert body in m
required=['Unsubmitted and unpublished','All 746 v0.6 claim definitions','No language, cipher family','not a blanket word-accuracy cap','need not be a martingale','never removed from the overall denominator','One strong-change case also remains unrefused','All three retain the close-change misses','anticipated stronger statement failed','not measured power','shrink but remain positive','not maximum likelihood','fixed operator grid is closed','both correlated witnesses','all fixed arms','no confidence intervals','Literal agreement across Eva-/EvaT','not coordinate ground truth','key is supplied, not recovered','unknown, not zero solutions','Oportet where we supplied Aperta','supper where we supplied super','no complete training truth','CENSORED rather than impossible','unique consistent key can therefore be wrong','not a native error-rate estimate','No language winner or posterior','prospective support and unique-full-set predictions fail','not a universal impossibility','Overlapping subsets are not independent trials','not mean a word is wrong or should be dropped','No positive subset reaches four','not switched to another caption','exact original source version','original individual binding is absent','do not prove scientific interpretations','Native validation/final material remains closed','No decipherment percentage']
for phrase in required:assert phrase.lower() in m.lower(),phrase
assert read('results/E374/v1/independent_validation.json')['final_predictions']['G4']=='FAIL'
assert read('results/E377/v1/independent_validation.json')['final_predictions']['G5']=='FAIL'
assert read('results/E378/v1/independent_validation.json')['final_predictions']['N3']=='FAIL'
assert read('results/E364/ancillary_E355_current_fixture_validation.json')['original_fixture_version_binding_absent']
assert read('results/E383/v1/validation.json')['status']=='PASS'
for c in read('results/E384/v1/inherited_figure_copy_receipts.json'):assert digest(c['source'])==digest(c['copy'])==c['sha256']
data=read('papers/component_cipher_controls/v0.7/figures/known_lexical_controls_data.json');assert len(data['rows'])==4 and data['positive_denominator_per_view']==32 and data['omission_denominator_per_view']==192 and data['no_native_rate_or_language_ranking'] and data['no_confidence_intervals']
points=0
for row in data['rows']:
    assert row['view'] in ('AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED') and len(row['values'])==7
    for label,d in row['values'].items():
        c=bykey[d['key']];assert d['claim_id']==c['id'] and d['value']==c['value'] and d['source']==c['source'] and d['path']==c['path'] and d['source_sha256']==digest(c['source']);points+=1
    values={k:d['value'] for k,d in row['values'].items()}
    assert values['positive_cases']==values['positive_complete_unique_true']+values['positive_complete_ambiguous']==32
    assert values['omission_cases']==values['omission_complete_no_match']+values['omission_complete_unique_wrong']+values['omission_complete_ambiguous']==192
assert points==28
with Image.open(P/'figures/known_lexical_controls.png') as im:assert im.size==(1980,900)
qa=read('data/metadata/E384_figure_visual_review.json');assert qa['figure_sha256']==digest(qa['figure_path']) and qa['all_panels_labels_counts_and_distinct_denominators_readable'] and qa['generated_figure_only_no_source_pixels']
links=0;files=list(P.glob('*.md'))+[root/'reports/E384_INTERNAL_METHODS_V07_REPORT.md']
for p in files:
    text=p.read_text(encoding='utf8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
        if target.startswith(('https://','http://')):continue
        local=(p.parent/target.split('#')[0]).resolve();assert local.is_relative_to(root) and local.exists(),(p,target);links+=1
    if p.name in ('manuscript.md','E384_INTERNAL_METHODS_V07_REPORT.md'):
        for phrase in ('Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**'):assert phrase in text
for p,h in reg['bindings'].items():
    if p.startswith('papers/component_cipher_controls/v0.'):assert digest(p)==h
assert reg['retrospective_known_outcomes'] and reg['internal_unsubmitted_unpublished'] and reg['no_new_corpus_analysis_or_pixels']
assert time.perf_counter()-start<reg['audit_seconds_cap']
dumpvalue=dict(status='pass',claims=len(claims),inherited_claims=746,new_claims=reg['new_claims'],figure_values=28,numeric_display_checks=displays,local_link_checks=links,inherited_definitions_and_old_editions_unchanged=True,all_new_negative_unknown_gates_preserved=True,original_fixture_version_gap_not_repaired=True,prior_fresh_defined_archive_audit='E383',no_second_global_byte_scan_claim=True,no_new_corpus_analysis=True,not_external_replication_or_peer_review=True,plain_language_complete=True,seconds=time.perf_counter()-start)
(R/'validation.json').write_text(json.dumps(dumpvalue,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(P/'audit_status.md').write_text('Internal exact claim, inherited-definition, display/link and figure audit PASS. E383 provides the separately dated complete declared-archive byte check. Physical readings are primed; original E355fixture-version gap remains. Not external replication or peer review. Unsubmitted and unpublished.\n',encoding='utf8')
(P/'readiness.md').write_text('Internal methods edition audited for exact claims, preserved definitions, displays/links and figure data. Unsubmitted and unpublished. No native language/key/sounds/meanings established. Human responsibility/authorship, novelty, source redistribution and external review unresolved; original fixture-version gap remains explicit.\n',encoding='utf8')
print(dumpvalue)
