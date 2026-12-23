from pathlib import Path
import sys,json,hashlib,re,math
sys.path.insert(0,str(Path.cwd()))
from PIL import Image
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/E479_preregistration.json')
frozen=load('data/metadata/E479_completed_build_binding_v1.json')
verify_bindings(reg['bindings']);verify_bindings(frozen['bindings']);check_guard('E479_PAPER_BUILD')
R=Path('results/E479/v1');P=Path('papers/component_cipher_controls/v0.8')
assert not (R/'independent_paper_audit.json').exists()
old=json.loads(Path('results/E384/v1/claims.json').read_text(encoding='utf8'))
allclaims=json.loads((R/'claims.json').read_text(encoding='utf8'))
new=json.loads((R/'new_claims.json').read_text(encoding='utf8'))
assert len(old)==936 and allclaims[:936]==old and allclaims[936:]==new
assert (P/'inherited_claims_v07.json').read_bytes()==Path('results/E384/v1/claims.json').read_bytes()
assert len(new)==len(reg['claims'])==35
for spec,row in zip(reg['claims'],new):
    value=json.loads(Path(spec['source']).read_text(encoding='utf8'))
    for key in spec['path']:value=value[key]
    assert value==spec['expected']==row['value'] and type(value)==type(spec['expected'])==type(row['value'])
    assert row==dict(**spec,value=value,source_sha256=hashlib.sha256(Path(spec['source']).read_bytes()).hexdigest())
assert load(R/'ledger_bound_before_prose.json')['claims_sha256']==sha(R/'claims.json')
by={v['id']:v for v in new};m=(P/'manuscript.md').read_text(encoding='utf8');displays=0
for value,cid in re.findall(r'([^\s|]+) \((C\d+)\)',m):
    expected=by[cid]['value']
    assert value==(format(expected,'.6f') if type(expected) is float else str(expected)),(value,cid)
    displays+=1
assert set(re.findall(r'\((C\d+)\)',m))==set(by)
required=['Unsubmitted and unpublished','No decipherment, language, key, sounds or meanings',
 'all 936 inherited claim definitions','not complete orthographic-syllable','No comparison here isolates',
 'not a native decoder accuracy','eight complete and four censored','already exposed TRAIN',
 'not pristine validation','not independent trials','not external linguistic replication',
 'not independent witness confirmation','earlier frame-fit refusals remain unchanged',
 'do not rescue poor native agreement','not a language or cipher-family rejection',
 'not calendars','hypothesis remains untested','claim a second global archive scan']
for phrase in required:
    assert phrase.lower() in m.lower(),phrase
# Match the actual wording when a limitation spans the source prose.
data=json.loads((P/'figures/continuation_consensus_data.json').read_text(encoding='utf8'))
ids=['C946','C947','C950','C948','C949']
assert data['category_claim_ids']==ids and data['category_counts']==[by[i]['value'] for i in ids]
assert sum(data['category_counts'])==data['all_queries']==by['C945']['value']==9807
assert data['partial_denominator']==by['C950']['value']==520
assert data['partial_wrong']==by['C951']['value']==53
assert data['partial_correct']==467 and data['partial_correct']+data['partial_wrong']==520
assert data['reused_TRAIN_not_independent_native_rates']
with Image.open(P/'figures/continuation_consensus.png') as im:assert im.size==(1980,990)
review=load('data/metadata/E479_figure_visual_review.json')
assert review['figure_sha256']==sha(review['figure_path'])
assert review['all_categories_counts_and_separate_denominators_readable'] and not review['source_pixels_viewed']
oldtable=Path('papers/component_cipher_controls/v0.7/claim_table.md').read_text(encoding='utf8')
assert (P/'claim_table.md').read_text(encoding='utf8').startswith(oldtable)
links=0
for path in list(P.glob('*.md'))+[Path('reports/E479_INTERNAL_METHODS_V08_REPORT.md')]:
    text=path.read_text(encoding='utf8')
    for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
        if target.startswith(('https://','http://')):continue
        dest=(path.parent/target.split('#')[0]).resolve()
        assert dest.is_relative_to(Path.cwd()) and dest.exists(),(path,target)
        links+=1
    if path.name in ['manuscript.md','E479_INTERNAL_METHODS_V08_REPORT.md']:
        for phrase in ['Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limitations.**','**Next step.**']:
            assert phrase in text
assert not load('results/E478/v1/canary_summary.json')['provisional_usefulness']
assert reg['retrospective_known_outcomes'] and reg['internal_unsubmitted_unpublished']
verify_bindings(frozen['bindings'])
dump(R/'independent_paper_audit.json',dict(status='pass',inherited_claims=936,new_claims=35,
 numeric_display_checks=displays,local_link_checks=links,figure_categories=5,
 separate_denominators_verified=True,old_claim_copy_and_definitions_unchanged=True,
 no_fresh_full_historical_byte_scan_claim=True,plain_language_complete=True,
 no_external_peer_review_or_decipherment=True))
(P/'audit_status.md').write_text('Internal exact new-claim, inherited-definition, figure-data, display and link audit PASS. Scoped fresh inputs only; prior archive audit remains separately dated. Not external replication or peer review. Unsubmitted and unpublished.\n',encoding='utf8')
(P/'readiness.md').write_text('Internal addendum audited, unsubmitted and unpublished. No native reading, language, sounds or meanings established. Human responsibility/authorship, novelty, source redistribution and external review unresolved.\n',encoding='utf8')
print(load(R/'independent_paper_audit.json'))
