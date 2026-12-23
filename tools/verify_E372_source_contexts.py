from pathlib import Path
import sys,gzip,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import check_guard,verify_bindings
reg=load('data/metadata/E372_scope_registration.json');verify_bindings(reg['bindings']);check_guard('E372_source_contexts_producer_v1')
def gz(p):
    with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(l) for l in f]
rows=gz(reg['TRAIN_ledger']);node=next(n for n in gz('results/E371/v1/PAIR_all_surface_nodes.jsonl.gz') if n['token']==reg['selected_surface']);p=load('results/E372/v1/all_fixed_okaiin_source_contexts.json')
assert [a['incidence'] for a in p]==node['incidence'];refs=set()
for a in p:
    e=a['incidence']
    for s in ('ZL','IT'):
        match=[r for r in rows if r['source_id']==s and r['locus_id']==e['locus_id']];assert len(match)==1 and match[0]==a['original_witness_rows'][s]
        r=match[0];assert r['split']=='train' and r['segments'][e['token_index']]=='okaiin';refs.add((s,r['locus_id']))
        header=re.match(r'^<([^,]+),(.)([A-Z][a-z0-9])(?:;[^>])?>',r['raw_source_lines']);assert header and header[1]==e['locus_id'] and header[2]==e['locator'] and header[3]==e['locus_type']
        if e['role']=='ILLUSTRATION':
            for name,offset in [('previous',-1),('following',1)]:
                n=[x for x in rows if x['source_id']==s and x['page']==r['page'] and x['locus_number']==r['locus_number']+offset];assert len(n)<=1
                assert a['numeric_source_neighbours'][s][name]==(n[0] if n else None)
                if n:refs.add((s,n[0]['locus_id']))
        else:assert a['numeric_source_neighbours']=={}
assert len(p)==28 and sum(a['incidence']['role']=='ILLUSTRATION' for a in p)==2
assert load('results/E372/v1/fixtures.json')==dict(tests=8,failures=0,errors=0)
out=Path('results/E372/v1/independent_validation.json');assert not out.exists();dump(out,dict(status='pass',incidence_records=len(p),original_row_references=2*len(p),unique_source_rows_including_neighbours=len(refs),all_contexts_exactly_replayed=True,raw_header_oracle=True,no_production_projection_import=True,not_independent_transcription_or_semantic_evidence=True))
print('E372 complete context projection independently replayed')
