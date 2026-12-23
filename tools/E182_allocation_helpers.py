"""E182 fixed TRAIN archive slots and allocation records; no tuning."""
import gzip,json,math,hashlib,random
from collections import defaultdict
from src.statistics.page_allocation_controls import checked_slots,allocation_groups
VIEWS=tuple(f'{w}_{p}' for w in ('ZL','IT') for p in ('strict-v1','uncertain-split-v1','uncertain-join-v1'))
SCOPES=('physical_group','development_fold');PERMUTATIONS=199;TAIL_TOLERANCE=1e-12

def read_slots(path,folds,split):
 with gzip.open(path,'rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
 for z in rows:
  assert z['length']==len(z['token']) and split[z['folio_group']]['split']=='train' and folds[z['folio_group']]==z['fold'] and z['page'] in split[z['folio_group']]['pages']
 slots=checked_slots([{k:z[k] for k in ('page','folio_group','fold','token','base_nll_bits')} for z in rows]);return rows,slots

def permutation_rng(fingerprint,scope):
 if scope not in SCOPES:raise ValueError('Unknown scope')
 return random.Random(int.from_bytes(hashlib.sha256(f'E182-allocation-v1|{fingerprint}|{scope}'.encode()).digest()[:16],'big'))

def contrast(observed,values):
 if len(values)!=PERMUTATIONS:raise ValueError('Exactly registered permutation count required')
 tail=sum(x<=observed+TAIL_TOLERANCE for x in values);return dict(permutations=PERMUTATIONS,tail_count=tail,conditional_tail=(1+tail)/(PERMUTATIONS+1),observed_total_nll_bits=observed,mean_null_total_nll_bits=math.fsum(values)/len(values),mean_null_minus_observed_bits=math.fsum(values)/len(values)-observed,minimum_null_total_nll_bits=min(values),maximum_null_total_nll_bits=max(values),small_tail_prediction_pass=(1+tail)/(PERMUTATIONS+1)<=.05)

def movable_summary(slots,scope):
 buckets=allocation_groups(slots,scope);eligible=[b for b in buckets if len({slots[i]['page'] for i in b})>=2 and len({slots[i]['token'] for i in b})>=2];indices={i for b in eligible for i in b};groups=defaultdict(set)
 for r in slots:groups[r['folio_group']].add(r['page'])
 return dict(strata=len(buckets),movable_strata=len(eligible),slots=len(slots),movable_slots=len(indices),physical_groups=len(groups),physical_groups_with_movable_slots=len({slots[i]['folio_group'] for i in indices}),pages=len({r['page'] for r in slots}),pages_with_movable_slots=len({slots[i]['page'] for i in indices}),single_page_physical_groups=sum(len(pages)==1 for pages in groups.values()),all_original_slots_retained=True)
