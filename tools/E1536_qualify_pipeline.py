"""Source-free end-to-end numeric certificates for E1536."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import E1536 as w
from collections import Counter
from math import log,exp,fsum
import copy,json

def fixture():
    B=[[.4,.3,.2,.1],[.1,.2,.3,.4]];Q=[.25]*4;records=[];split={};folds={};membership={}
    for f in range(3):
        for z,label in enumerate(('A','B')):
            g='g'+str(f)+label;page=g+'r';split[g]=dict(split='train',pages=[page]);folds[g]=f;membership[g]=label
            pairs=([[2,0],[0,0]] if z==0 else [[3,1],[1,1]]) if f==0 else ([[0,0],[0,1,0]] if z==0 else [[1,1],[1,0,1]])
            for states in pairs:
                i=len(records);records.append(dict(source_index=i,locus='owned.'+str(i),page=page,group=g,fold=f,states=states,lengths=[1]*len(states),tail_digest=w.sha256(w.encode(states)).hexdigest()))
    features=[dict(word_digest=w.sha256(('owned'+str(i)).encode()).hexdigest(),length=1,flags=i) for i in range(4)];geo=dict(rows=records,features=features);num=dict(rows=[],fits={});old=dict(rows=[],fits={})
    for f in range(3):
        counts=Counter(x for r in records if r['fold']!=f for x in r['states']);classes={z:Counter(x for r in records if r['fold']!=f and membership[r['group']]==z for x in r['states']) for z in ('A','B')};groups={z:sorted(g for g in membership if folds[g]!=f and membership[g]==z) for z in ('A','B')}
        odds=[log((classes['A'][i]+.5)/(classes['B'][i]+.5)) for i in range(4)]
        def avg(b):return fsum(Q[i]*exp(w.sigmoidlog(odds[i]+b)) for i in range(4))
        lo,hi=-128.,128.
        for _ in range(200):
            m=(lo+hi)/2
            if avg(m)<.5:lo=m
            else:hi=m
        bias=(lo+hi)/2;mean=avg(bias);fit=dict(prior_exact='1/2',fitting_groups=groups,count_digest=w.sha256(w.encode(dict(counts))).hexdigest(),class_digests={z:w.sha256(w.encode(dict(c))).hexdigest() for z,c in classes.items()});cert=dict(prior=.5,gate_mean=mean,normalizers=[2*mean,2*(1-mean)],bias=bias,vocabulary=len(counts),unseen_gate=exp(w.sigmoidlog(bias)));num['fits'][str(f)]=fit;old['fits'][str(f)]=fit|dict(lexical=cert)
        for r in records:
            if r['fold']!=f:continue
            ids=r['states'];bs=[[log(B[z][x]) for x in ids] for z in (0,1)];cs=[[log(Q[x])+w.sigmoidlog((1 if z==0 else -1)*(odds[x]+bias))-log(.5) for x in ids] for z in (0,1)];scores=[];post=[[log(.5)]*2 for _ in range(2)]
            for j,x in enumerate(ids):
                increments=[]
                for k,L in enumerate((bs,cs)):
                    terms=[post[k][z]+L[z][j] for z in (0,1)];inc=w.lse(terms,True);post[k]=[t-inc for t in terms];increments.append(inc-log(Q[x]))
                scores.append([(increments[0]-increments[1])/w.LN2,increments[0]/w.LN2,increments[1]/w.LN2])
            novel=[counts[x]==0 for x in ids];identity={k:r[k] for k in ('source_index','locus','page','group','fold')};num['rows'].append(identity|dict(words=len(ids),novel=novel,tail_digest=r['tail_digest'],component_prefixes=dict(profile=[[fsum(xs[:j]) for j in range(len(xs)+1)] for xs in bs])));old['rows'].append(identity|dict(novel=novel,word_digest=r['tail_digest'],scores=scores))
    return num,geo,old,split,folds

def main():
    containers=fixture();outputs=[];maximum=0.
    for audit in (False,True):
        d=w.project(*containers,audit,lambda:None,lambda r:None);assert d['support']['lines']==12 and d['support']['novel_words']==2 and d['support']['novel_conditioned_targets']==2 and d['support']['conditioned_targets']==12
        outputs.append(w.analyze(d,audit,1536000));maximum=max(maximum,d['maximum_original_ratio_error'])
    delta=w.compare(*outputs);w.compare(outputs[0],json.loads(w.encode(outputs[0])))
    for kind in ('num_role','old_role','split','fold','duplicate','fit_leak','novelty','prefix','digest'):
        n,g,o,sp,fs=copy.deepcopy(containers)
        if kind=='num_role':n['rows'][0]['analysis_role']='validation'
        if kind=='old_role':o['rows'][0]['analysis_role']='validation'
        if kind=='split':sp[g['rows'][0]['group']]['split']='validation'
        if kind=='fold':fs[g['rows'][0]['group']]=4
        if kind=='duplicate':g['rows'][1]['source_index']=g['rows'][0]['source_index']
        if kind=='fit_leak':n['fits']['0']['fitting_groups']['A'].append(g['rows'][0]['group']);o['fits']['0']['fitting_groups']['A'].append(g['rows'][0]['group'])
        if kind=='novelty':n['rows'][0]['novel'][0]=not n['rows'][0]['novel'][0]
        if kind=='prefix':n['rows'][0]['component_prefixes']['profile'][0].pop()
        if kind=='digest':o['rows'][0]['word_digest']='wrong'
        try:w.project(n,g,o,sp,fs,False,lambda:None,lambda r:None)
        except (AssertionError,KeyError):pass
        else:raise AssertionError('bad numeric projection accepted '+kind)
    for sign,label in ((1,'PRODUCTIVE_BETWEEN_LINE_FORECAST_GAIN'),(-1,'LEXICAL_BETWEEN_LINE_FORECAST_GAIN'),(0,'UNRESOLVED')):
        summaries={s:{k:dict(summary=dict(mean=(sign if k=='glyph_lexical' else abs(sign)),low=(sign if k=='glyph_lexical' else abs(sign)),high=(sign if k=='glyph_lexical' else abs(sign)))) for k in w.METRICS} for s in ('all','novel')};assert w.decision({'a':dict(bootstrap=summaries),'b':dict(bootstrap=summaries)})==label
    result=dict(source_reads=0,status='PASS',full_numeric_projection_and_legacy_ratios=True,ratio_maximum_error=maximum,independent_full_pipeline_delta=delta,novel_and_pooled_count_reconstruction=True,wrong_role_fold_fit_identity_novelty_prefix_digest_refused=9,full_JSON_roundtrip=True,independent_group_resamples=True,all_decision_directions=True)
    w.base.write(w.OUT+'/owned_pipeline_qualification.json',result);print(json.dumps(result))

if __name__=='__main__':main()
