from pathlib import Path
import sys,json,re,hashlib,time
sys.path.insert(0,str(Path.cwd()))
from tools.research_checkpoint_helpers import check_guard
root=Path.cwd();start=time.perf_counter()
def read(p):return json.loads((root/p).read_text(encoding='utf-8-sig'))
def sha(p):
    with (root/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
reg=read('data/metadata/E363_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E363_same_clock_source_v1');assert read('results/E363/v1/fixtures.json')==dict(tests=6,failures=0,errors=0)
original=read('results/E351/v1/selected_page_line_ledger.json');pairs=read('results/E352/v1/paired_label_ledger.json')
ids=set()
for r in original:
    if r['page']==reg['page'] and r['source_id']=='ZL' and r['locus_type']=='Lz':
        comments=re.findall(r'<(![^<>]*)>',r['raw_text'])
        if reg['clock'] in comments:ids.add(r['locus_id'])
found=sorted([p for p in pairs if p['locus_id'] in ids and p['page']==reg['page']],key=lambda p:int(p['locus_id'].split('.')[-1]));assert len(found)==len(ids)
assert found==read('results/E363/v1/selected_pairs.json')
raw=[r for r in original if r['page']==reg['page'] and r['locus_id'] in ids and r['source_id'] in ('ZL','IT')];assert raw==read('results/E363/v1/selected_raw_witness_records.json') and len(raw)==2*len(found)
for p in found:
    for source in ('ZL','IT'):
        candidates=[r for r in raw if r['source_id']==source and r['locus_id']==p['locus_id']];assert len(candidates)==1;r=candidates[0]
        assert r['split']=='train' and r['raw_text']==p[source+'_raw_text'] and r['page']==p['page']
extra=[p for p in found if p['locus_id']!=reg['old_target'] and p['both_plain'] and p['plain_equal']];chosen=extra[0] if extra else None;freeze=read('data/metadata/E363_next_candidate_freeze.json');assert freeze['selected_pair']==chosen and freeze['source_ledger_sha256']==sha('results/E352/v1/paired_label_ledger.json')
summary=dict(selected_clock_pairs=len(found),both_plain_equal=sum(p['both_plain'] and p['plain_equal'] for p in found),next_locus=None if chosen is None else chosen['locus_id'],no_radius_or_coordinate_truth=True,all_uncertainty_retained=True);assert summary==read('results/E363/v1/summary.json')
p=read('results/E363/v1/predictions.json');assert p['P1']=='PENDING_INDEPENDENT' and p['P2']==('PASS' if len(found)>=2 else 'FAIL') and p['P3']==('PASS' if chosen is not None else 'FAIL')
v=dict(status='pass',selected_pairs=len(found),raw_witness_records=len(raw),independent_original_raw_comment_selection=True,no_production_selector_import=True,all_source_hashes_unchanged=True,unknowns_not_excluded_by_selection=True,final_predictions=dict(P1='PASS',P2=p['P2'],P3=p['P3']),seconds=time.perf_counter()-start);assert v['seconds']<=300
(root/'results/E363/v1/independent_validation.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8');print(v)
