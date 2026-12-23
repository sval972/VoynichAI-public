"""Independent original-reference and adjacency replay; E340 reference lineage.

No production parser/extractor/probability imports. TRAIN metadata and already
exposed selected references only, before new fitting or aggregate interpretation.
"""
from collections import defaultdict
from tools.run_positional_inventory import load,readgz
from tools.E346_native_MAP_spec import VIEWS,GROUPS,MIN_PAIRS,MIN_SUPPORTED_GROUPS
def input_gate():
 selected=readgz('results/E330/v1/selected_references.jsonl.gz');assert len(selected)==1959;split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];elig={r['group']:r for r in load('results/E329/v1/group_eligibility.json')};union=set(load('results/E329/v1/exclusion_union.json')['groups']);review=load('results/LR027/documentary_exposure_review_v2.json');blocks=defaultdict(list);keys=set();indices=set()
 for j,r in enumerate(selected):
  row=r['original_reference']['input_row'];g=r['group'];i=row['token_index'];w=row['token'];assert g in GROUPS and r['view'] in VIEWS and split[g]['split']=='train' and r['original_development_fold']==folds[g] and elig[g]['eligible_train'] and g not in union and g not in review['manual_group_inventory'];assert r['role']==('FIRST' if i==0 else 'OTHER');assert row['folio_group']==g and type(i)==int and i>=0 and w and len(w)<=4096 and not set(w)-set('abcdefghijklmnopqrstuvwxyz') and row['page'] and row['locus_id'];key=(r['view'],g,row['page'],row['locus_id'],i);assert key not in keys and r['E263_prediction_index'] not in indices;keys.add(key);indices.add(r['E263_prediction_index']);blocks[key[:-1]].append((i,j,r))
 allpairs=[]
 for (view,g,page,locus),rr in blocks.items():
  ordered=sorted(rr,key=lambda x:x[0])
  for (i,j,r),(ii,k,t) in zip(ordered,ordered[1:]):
   if ii!=i+1:continue
   allpairs.append(dict(view=view,group=g,page=page,locus_id=locus,previous_token_index=i,target_token_index=ii,previous_selected_index=j,target_selected_index=k,previous_reference=r,target_reference=t,previous=r['original_reference']['input_row']['token'],target=t['original_reference']['input_row']['token']))
 allpairs.sort(key=lambda r:r['previous_selected_index']);assert allpairs==readgz('results/E340/v1/all_original_pairs.jsonl.gz') and len(allpairs)==1602;pool={(v,g):[r for r in allpairs if r['view']==v and r['group']==g] for v in VIEWS for g in GROUPS};support={v:dict(group_pairs={g:len(pool[v,g]) for g in GROUPS},supported_groups=sum(len(pool[v,g])>=MIN_PAIRS for g in GROUPS)) for v in VIEWS};ready=all(r['supported_groups']>=MIN_SUPPORTED_GROUPS for r in support.values());return allpairs,pool,support,ready
