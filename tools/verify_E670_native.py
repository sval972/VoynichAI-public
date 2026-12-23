from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E670_inputs import inputs,view
from tools.E670_independent_neighborhoods import expected
from tools.E670_record_tables import package,Tables
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze','native_freeze']:verify_bindings(load('data/metadata/E670_'+n+'.json')['bindings'])
check_guard('E670_NATIVE_NEIGHBORHOODS');out=Path('results/E670/v1/NATIVE');s=load(out/'summary.json');assert s['status']=='COMPLETE'
p=load('data/metadata/E670_preregistration.json');data=inputs();rows=iter(read(out/'all_eligible_centers.jsonl.gz'));t=Tables();index={};start=time.monotonic();visited=[]
for k,e in sorted(data.items()):
    source,locus=k;other=data.get(('IT' if source=='ZL' else 'ZL',locus));visited.append(list(k))
    for desc in p['descriptors']:
        for r in expected(view(e,desc),view(other,desc)):
            x=next(rows);assert x==package(e,other,desc,r);t.add(x);key=(source,locus,desc,r['center_index']);assert key not in index;index[key]=x
            if r['other_center_index'] is not None:
                for entry,center in [(e,r['center_index']),(other,r['other_center_index'])]:
                    for seg in entry['segments'][center-1:center+2]:
                        assert entry['row']['raw_text'][seg['between_raw_start']:seg['between_raw_end']]==seg['text'] and seg['is_plain_EVA']
                        allowed={'SOURCE_PERIOD'} if desc=='CONSERVATIVE_P0P1_LOCAL' else {'SOURCE_PERIOD','LOCUS_EDGE'}
                        assert {seg['left_origin_kind'],seg['right_origin_kind']}<=allowed
    if time.monotonic()-start>600:raise TimeoutError('Audit cap')
assert next(rows,None) is None
matches=0
for (source,locus,desc,i),x in index.items():
    r=x['comparison'];j=r['other_center_index']
    if j is None:continue
    back=index[('IT' if source=='ZL' else 'ZL',locus,desc,j)]['comparison'];assert back['other_center_index']==i and back['triple']==r['triple'];matches+=1
table,words=t.value();assert table==s['tables'] and words==load(out/'all_matched_center_types.json') and len(data)==5464==s['visited_source_loci'] and load(out/'training_exposure.json')['record_keys']==visited
for w in words:
    text=w['word'];period=next(n for n in range(1,len(text)+1) if len(text)%n==0 and text[:n]*(len(text)//n)==text)
    assert w['power']==dict(length=len(text),maximal_exponent=len(text)//period,primitive_root_length=period,primitive_root=list(text[:period]))
dump(out/'independent_audit.json',dict(all_complete=True,eligible_centers=len(index),reciprocal_directed_matches=matches,canonical_pairs=matches//2,P1='PASS',P2='PASS',P3='PASS',no_matching_producer_import=True,shared_formatting_and_count_tables_disclosed=True,all_matched_raw_intervals_and_boundary_kinds_checked=True,seconds=time.monotonic()-start));print(dict(centers=len(index),directed_matches=matches))
