from pathlib import Path
from collections import Counter,defaultdict
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.research_checkpoint_helpers import check_guard
T=time.perf_counter();R=Path('results/E329/v1');reg=load('data/metadata/E329_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
check_guard('E329_native_metadata_readiness_v1');assert load(R/'fixtures.json')==dict(tests=3,failures=0,pass_=True)
reasons=defaultdict(set)
def add(groups,reason):
    for group in groups:reasons[group].add(reason)
add(load('data/metadata/E262_preregistration_v2.json')['documentary_excluded_groups'],'E262v2');add(load('results/LR021/v1/documentary_exposure.json')['folio_groups_explicit_or_bifolio_referenced'],'LR021')
l=load('results/LR022/v1/documentary_exposure.json');add(l['folio_groups']+l['additional_banner_groups']+[l['additional_compound_group']],'LR022')
l=load('results/LR023/v1/documentary_exposure.json');add(l['explicit_or_range_endpoint_groups'],'LR023_explicit')
for value in l['broad_ranges']:
    left,right=value.split('_');start=int(left[1:]);end=int(right[1:]);assert start<=end
    add(['f'+str(i) for i in range(start,end+1)],'LR023_range_'+value)
split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];records=[];support=Counter();eligible=[]
for group,meta in sorted(split.items()):
    why=set(reasons[group])
    for part in group.split('_'):
        assert part.startswith('f') and part[1:].isdigit();why.update(reasons.get(part,set()))
    out=bool(why);fold=folds.get(group);ok=meta['split']=='train' and not out
    if meta['split']=='train':assert fold in range(5)
    if ok:eligible.append(group);support[fold]+=1
    records.append(dict(group=group,original_split=meta['split'],original_fold=fold,documentary_excluded=out,exclusion_reasons=sorted(why),eligible_train=ok))
# defaultdict lookup creates empty entries: only source-exclusion keys belong in union.
reasons={g:rs for g,rs in reasons.items() if rs}
assert load(R/'group_eligibility.json')==records and load(R/'exclusion_union.json')==dict(groups=sorted(reasons),reasons={g:sorted(rs) for g,rs in sorted(reasons.items())})
ready=len(eligible)>=5 and all(support[f]>=1 for f in range(5));s=load(R/'summary.json');assert s['eligible_train_groups']==eligible and s['eligible_fold_support']=={str(f):support[f] for f in range(5)} and s['no_token_or_image_read'] and s['no_model_fit_or_native_score'] and s['registration_sha256']==sha('data/metadata/E329_preregistration.json')
pred=dict(exclusion_union_compounds_folds_three_fixtures_exact=True,metadata_five_fold_readiness=ready,operational_60seconds_peak256MiB=s['seconds']<=60 and s['memory']['peak_working_set_bytes']<256*2**20);assert s['predictions']==pred and s['joint_readiness_pass']==all(pred.values());assert time.perf_counter()-T<=60;numerical=time.perf_counter()-T;prior=prior_checks();dump(R/'validation.json',dict(status='pass',predictions=pred,joint_readiness_pass=all(pred.values()),eligible_train_groups=eligible,eligible_fold_support={str(f):support[f] for f in range(5)},independent_integer_ranges_and_constituents_no_producer_import=True,no_token_or_image_read=True,numerical_seconds=numerical,prior_unique_hash_checks=len(prior),total_seconds=time.perf_counter()-T));print(dict(status='pass',readiness=ready,fold_support=dict(support)))
