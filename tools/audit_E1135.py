"""One NEWauthorized metadata-prefix pass/file plus exact count ensemble audit."""
import sys,time,gzip,json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1135_io import authorize,begin_pass,load,sha,write,gzload
from tools.E1135_oracle import project_independent,exact_logs
VIEWS=('ZL_EVA','IT_EVA')
def close(a,b):assert abs(a-b)<=1e-9,(a,b,abs(a-b))
def quantile(values,p):
    vs=sorted(values);q=(len(vs)-1)*p;i=int(q);return vs[i] if i==len(vs)-1 else vs[i]+(q-i)*(vs[i+1]-vs[i])
def main():
    start=time.monotonic();prep,approval=authorize();assert load('results/E1135/v1/complete.json')['complete'];assert not (R/'results/E1135/v1/FAILED.json').exists()
    for p,h in load('results/E1135/production_output_freeze.json')['bindings'].items():assert sha(p)==h,p
    work=R/'results/E1135/audit_work';work.mkdir(exist_ok=False);opened=[];projected={};split=load('data/metadata/folio_split.json');models=load('results/shared_count_transport_preparation/TRAIN_models.json')['models'];maxlog=0.;maxgain=0.;groupchecks=0
    try:
        for view in VIEWS:
            path=f'results/E1111/v1/{view}/occurrences.jsonl.gz';begin_pass(work,'auditor',view,True,path,prep['sources'][path]);opened.append(view)
            with gzip.open(R/path,'rb') as stream:rows=project_independent(stream,prep,split)
            packet=gzload(f'results/E1135/v1/{view}_counts.json.gz');assert rows==packet['rows'] and packet['original_derived_path']==path and packet['original_derived_sha256']==prep['sources'][path];projected[view]=rows
        readiness=[]
        for view in VIEWS:
            rows=projected[view];ns={g:len([r for r in rows if r['group']==g]) for g in prep['groups']};n=sum(ns.values());nonempty=sum(v>0 for v in ns.values());multi=sum(v>1 for v in ns.values());readiness.append(dict(configuration=view,lines=n,nonempty_groups=nonempty,multiline_groups=multi,group_lines=ns,ready=n>=100 and nonempty>=10 and multi>=10))
        assert readiness==load('results/E1135/v1/readiness.json');summary=load('results/E1135/v1/summary.json');passed=[]
        if not all(r['ready'] for r in readiness):assert summary['outcome']=='UNASSESSABLE_SUPPORT' and summary['configurations']==[]
        else:
            for vi,view in enumerate(VIEWS):
                old=load(f'results/E1135/v1/{view}_summary.json');groups=[];empty=[]
                for g in sorted(prep['groups']):
                    rs=[r for r in projected[view] if r['group']==g]
                    if not rs:empty.append(dict(group=g,status='NO_ELIGIBLE_LINES',n=0));continue
                    stored=old['groups'][len(groups)];assert stored['group']==g and stored['source_rows']==rs;s=stored['score'];logs=exact_logs([r['word_count'] for r in rs],models[view]['mus']);d=max(abs(s['independent_log_probability']-logs['independent']),abs(s['shared_log_probability']-logs['shared']));maxlog=max(maxlog,d);assert d<=1e-9
                    for f,q in zip(s['folds'],logs['folds']):close(f['independent_log_probability'],q['independent']);close(f['shared_log_probability'],q['shared'])
                    gain=(logs['shared']-logs['independent'])/math.log(2);close(s['gain_bits'],gain);close(s['gain_bits_per_line'],gain/len(rs));maxgain=max(maxgain,abs(s['gain_bits']-gain));groups.append(dict(group=g,gain=gain,n=len(rs)));groupchecks+=1
                assert empty==old['empty_groups'];values=[g['gain']/g['n'] for g in groups];rng=np.random.Generator(np.random.PCG64(1135000+vi));indices=rng.integers(0,len(groups),size=(2000,len(groups))).tolist();draws=[math.fsum(values[i] for i in row)/len(groups) for row in indices];s=old['summary'];assert indices==s['indices']
                for a,b in zip(draws,s['draws']):close(a,b)
                mean=math.fsum(values)/len(groups);low=quantile(draws,.025);high=quantile(draws,.975);close(mean,s['mean']);close(low,s['low']);close(high,s['high']);close(math.fsum(g['gain'] for g in groups)/sum(g['n'] for g in groups),s['pooled']);assert s['negative_groups']==sum(v<0 for v in values) and s['zero_groups']==sum(v==0 for v in values);p=mean>.05 and low>0;assert p==s['passed'];passed.append(p)
                assert time.monotonic()-start<prep['phase_seconds'],'600secondauditcap'
            expected='SHARED_COUNT_TRANSPORT_SUPPORTED' if all(passed) else 'CRITERION_NOT_MET';assert expected==summary['outcome']
        write('results/E1135/audit.json',dict(audit='PASS',outcome=summary['outcome'],seconds=time.monotonic()-start,new_auditor_source_passes=len(opened),projected_lines=sum(len(r) for r in projected.values()),groups_checked=groupchecks,max_count_log_residual=maxlog,max_gain_bits_residual=maxgain,wordbody_parsed=False,original_fullsource_audit=False,independent_prefix_counter_and_Fraction_ensemble=True));print('E1135auditPASS',summary['outcome'],round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        write('results/E1135/audit_FAILED.json',dict(type=type(e).__name__,message=str(e),original_partial=True,auditor_passes_started=opened,all_remaining_new_passes_retired=True,seconds=time.monotonic()-start));raise
if __name__=='__main__':main()
