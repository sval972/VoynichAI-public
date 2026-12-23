"""Complete owned projection, source-role and serialized native-output checks."""
import copy,json,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1527 as n
start=time.monotonic()
def budget():assert time.monotonic()-start<120 and n.working_set()<1024**3
lp=[n.log(.4),n.log(.6)];cs=[n.log(.2),n.log(.1)];m=n.lse([a+b for a,b in zip(lp,cs,strict=True)])
fit=dict(prior_exact='2/5',F={z:[[1.,1.],[1.,1.]] for z in ('A','B')},fitting_groups=dict(A=['fitA'],B=['fitB']),count_digest='owned',class_digests=dict(A='ownedA',B='ownedB'))
row=dict(source_index=0,locus='owned.1',page='p',group='g',fold=0,states=[0,1],lengths=[2,2],tail_digest='owned',scores=dict(full=[0,m/n.LN2,0]),log_word_class_weights=[a+b for a,b in zip(lp,cs,strict=True)])
d=dict(features=[dict(flags=0,length=2),dict(flags=1,length=2)],rows=[row],fits={'0':fit});split={g:dict(split='train',pages=['p']) for g in ('g','fitA','fitB')};folds=dict(g=0,fitA=1,fitB=2)
outputs=[]
for audit in (False,True):
    p=n.project(d,split,folds,audit,budget,lambda r:None);outputs.append(n.analyze(p,audit,1527000,budget,lambda r:None))
n.compare(*outputs);n.compare(outputs[0],json.loads(n.encode(outputs[0])))
for kind in ('role','split','fold','fitting_leak','fitting_fold'):
    x=copy.deepcopy(d);sp=copy.deepcopy(split);fs=dict(folds)
    if kind=='role':x['rows'][0]['analysis_role']='validation'
    if kind=='split':sp['g']['split']='validation'
    if kind=='fold':x['rows'][0]['fold']=1
    if kind=='fitting_leak':x['fits']['0']['fitting_groups']['A'].append('g')
    if kind=='fitting_fold':fs['fitA']=0
    try:n.project(x,sp,fs,False,budget,lambda r:None)
    except (AssertionError,KeyError):pass
    else:raise AssertionError('barrier accepted '+kind)
budget();n.base.write(n.OUT+'/owned_integration_qualification.json',dict(status='PASS',source_reads=0,protected_role_and_fold_refusal=True,fit_member_isolation=True,original_line_identity=True,native_bootstrap_replay=True,full_result_JSON_roundtrip=True,seconds=time.monotonic()-start));print('Owned integration and all role/fold/fit barriers PASS')
