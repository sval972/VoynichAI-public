from pathlib import Path
import sys,json,gzip,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard
reg=load('data/metadata/E370_preregistration.json')
for p,h in reg['bindings'].items():assert sha(p)==h,p
check_guard('E370_source_neighbors_producer_v1');assert load('results/E370/v1/fixtures.json')==dict(tests=8,failures=0,errors=0)
with gzip.open(reg['TRAIN_ledger'],'rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
expected=[]
for n in reg['target_numbers']:
    for s in ('ZL','IT'):
        selected={offset:[r for r in rows if r['source_id']==s and r['page']=='f76r' and r['locus_number']==n+offset] for offset in (-1,0,1)}
        assert len(selected[0])==1 and all(len(v)<=1 for v in selected.values())
        target=selected[0][0];before=selected[-1][0] if selected[-1] else None;after=selected[1][0] if selected[1] else None
        assert target['split']=='train' and target['text_without_comments']=='s' and target['locus_type']=='L0' and target['locator']=='*'
        if after is None:same_line=start=None
        else:
            assert after['split']=='train'
            header=re.match(r'^<f76r\.\d+,(.)([A-Z][a-z0-9])(?:;[^>])?>',after['raw_source_lines']);assert header
            same_line=header[1]=='=' and header[2] in ('P0','P1');start='<%>' in after['raw_text'];assert start==after['paragraph_start']
        expected.append(dict(source_id=s,locus_number=n,previous=before,target=target,following=after,following_same_line_paragraph=same_line,following_paragraph_start=start))
assert expected==load('results/E370/v1/source_neighbors.json')
def grade(key):
    vs=[r[key] for r in expected]
    if any(v is None for v in vs):return 'UNKNOWN'
    if any(v is False for v in vs):return 'FAIL'
    return 'PASS'
pred=dict(S1='PASS',S2=grade('following_same_line_paragraph'),S3=grade('following_paragraph_start'));old=load('results/E370/v1/source_predictions.json');assert old['S1']=='PENDING_INDEPENDENT' and old['S2']==pred['S2'] and old['S3']==pred['S3']
dump(Path('results/E370/v1/source_independent_validation.json'),dict(status='pass',source_context_records=len(expected),final_source_predictions=pred,raw_header_and_annotation_oracle=True,no_production_neighbor_import=True,conditioned_source_readiness_not_independent_statistical_confirmation=True,all_sources_unchanged=True))
print(dict(status='pass',source_context_records=len(expected),predictions=pred))
