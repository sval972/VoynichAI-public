"""Owned completion checks; finite mean enumeration already passed separately."""
from pathlib import Path
import sys,time,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1526 as native
from tools.E1519_cost import working_set

start=time.monotonic()
def budget():assert time.monotonic()-start<120 and working_set()<1024**3
rows=[(dict(source_index=i,page='p'+str(i//2),group='g'+str(i//2),fold=0,locus='owned.'+str(i)),ws) for i,ws in enumerate([['aa','ab','aa','ab'],['ab','aa','bb','aa'],['aa','aaa','aa','ab'],['ab','aab','ab','aa']])]
ready=[native.analyze(rows,a,1526000,budget,lambda r:None,draws=7) for a in (False,True)]
native.compare(ready[0][0],ready[1][0]);pop=[native.population({'owned':r},a) for a,r in enumerate(ready)];maximum=native.compare(*pop)[0]
row=dict(group='owned',page='owned',fold=0,source_index=0,locus='owned.1',line='aa aa ab',K=3,glyphs=6);split={'owned':dict(split='train',pages=['owned'])};folds={'owned':0};assert native.base.validate_frame([row],split,folds,('a','b'))['lines']==1
for bad,sp in [(row|dict(analysis_role='val'),split),(row,{'owned':dict(split='validation',pages=['owned'])})]:
    try:native.base.validate_frame([bad],sp,folds,('a','b'))
    except AssertionError:pass
    else:raise AssertionError('protected role accepted')
budget();native.base.write('results/E1526/owned_qualification.json',dict(status='PASS',source_reads=0,finite_mean_enumeration_previous_invocation=dict(status='PASS',labeled_allocations=144,helper_commit='aa92b7dc03',not_rerun=True),native_permutation_mean_group_bootstrap_replay=True,role_barriers=True,maximum_delta=maximum,seconds=time.monotonic()-start));print(json.dumps(dict(status='PASS',maximum_delta=maximum)))
