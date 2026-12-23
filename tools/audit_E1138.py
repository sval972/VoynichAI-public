"""Independent prefix occurrence-list formula, exact rows and suffix/bootstrap."""
import sys,time,math,json
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1138_io import load,gz,verify,inputs,identity,fold,VIEWS,save
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END

def quantile(xs,p):
    xs=sorted(xs);x=(len(xs)-1)*p;i=int(x);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(x-i)
def near(a,b,tol=1e-9):assert abs(a-b)<=tol,(a,b)

def main():
    start=time.monotonic();reg=load('data/metadata/E1138_preregistration.json')
    for p in ('data/metadata/E1138_preregistration.json','data/metadata/E1138_code_freeze.json','results/E1138/production_output_freeze.json'):verify(load(p))
    deadline=start+reg['audit_seconds'];completed=0;events=0;groups_checked=0;maxevent=0.;maxline=0.;maxfull=0.;configs=[];normalizations=0
    for vi,view in enumerate(VIEWS):
        folder=f'results/E1138/v1/{view}';rows=inputs(view);bygroup=defaultdict(list)
        for f in range(5):
            snapshot,target=fold(view,f,rows);law=LineOracle(snapshot)
            for r,old,bindings in target:
                stored=gz(f'{folder}/fold{f}/prediction_{r["source_index"]}.json.gz');assert identity(r)=={k:stored[k] for k in identity(r)} and bindings==stored['bindings'];parts=r['original_line'].split(' ');prefix=' '.join(parts[:2])+' ';suffix=' '.join(parts[2:]);assert prefix==stored['provided_prefix'] and suffix==stored['target_suffix'];state=(S,prefix[0]);occ=[];prefixlogs=[law.initial[prefix[0]]]
                for u in prefix[1:]:
                    prefixlogs.append(law.rowlog(state)[u])
                    if u!=' ':occ.append((state,u))
                    state=(state[-1],u)
                cnt=defaultdict(Counter)
                for h,u in occ:cnt[h][u]+=1
                parameters=[dict(context=list(h),counts=dict(sorted(c.items()))) for h,c in sorted(cnt.items())];assert parameters==stored['prefix_parameters'];base=[];local=[];assert len(stored['events'])==len(suffix)+1
                for i,(u,e) in enumerate(zip([*suffix,END],stored['events'])):
                    p=law.row(state);g=sum(p[z] for z in law.glyphs);n=sum(h==state for h,z in occ);c=sum(h==state and z==u for h,z in occ);q={z:((20*p[z]+g*sum(h==state and v==z for h,v in occ))/(20+n) if z in law.glyphs else p[z]) for z in p};assert sum(q.values())==1 and all(q[z]>0 for z in q);assert sum(q[z] for z in law.glyphs)==g;normalizations+=1
                    assert all(q[z]==p[z] for z in p if z not in law.glyphs);glyph=u in law.glyphs;lp=math.log(float(p[u]));lq=math.log(float(q[u]));expected=dict(index=i,context=list(state),unit=u,glyph=glyph,prefix_glyph_total=n,prefix_unit_count=c,GLOBAL_probability=str(p[u]),PREFIX_GLYPH_probability=str(q[u]))
                    assert all(e[k]==v for k,v in expected.items());d=max(abs(lp-e['GLOBAL_log_probability']),abs(lq-e['PREFIX_GLYPH_log_probability']));maxevent=max(maxevent,d);assert d<=1e-9;base.append(lp);local.append(lq);state=(state[-1],u);events+=1
                a=math.fsum(base);b=math.fsum(local);gain=math.fsum(y-x for x,y in zip(base,local));ng=sum(u!=' ' for u in suffix);assert ng==stored['suffix_glyphs'] and stored['nonglyph_gain_nats']==0
                for x,y in ((a,stored['GLOBAL_suffix_log_probability']),(b,stored['PREFIX_GLYPH_suffix_log_probability']),(gain,stored['gain_nats']),(math.fsum(prefixlogs),stored['GLOBAL_prefix_log_probability'])):maxline=max(maxline,abs(x-y));near(x,y)
                df=abs(a+math.fsum(prefixlogs)-old);maxfull=max(maxfull,df);assert df<=1e-9;near(law.full_log_probability(list(r['original_line'])),old);bygroup[r['group']].append(dict(source_index=r['source_index'],fold=f,glyphs=ng,a=a,b=b,gain=gain/math.log(2)));completed+=1;assert time.monotonic()<deadline
            print('audit',view,f,completed,round(time.monotonic()-start,2),flush=True)
        gs=[]
        for g,rs in sorted(bygroup.items()):
            z=load(f'{folder}/group_{g}.json');n=sum(r['glyphs'] for r in rs);gain=math.fsum(r['gain'] for r in rs);assert z['group']==g and z['fold']==rs[0]['fold'] and z['lines']==len(rs) and z['suffix_glyphs']==n and z['source_indices']==[r['source_index'] for r in rs]
            for a,b in ((gain,z['gain_bits']),(math.fsum(r['a'] for r in rs),z['GLOBAL_log_probability']),(math.fsum(r['b'] for r in rs),z['PREFIX_GLYPH_log_probability'])):near(a,b,1e-8)
            near(gain/n,z['gain_bits_per_suffix_glyph'],1e-10);gs.append((gain,n));groups_checked+=1
        rng=np.random.Generator(np.random.PCG64(1138000+vi));indices=rng.integers(0,len(gs),size=(2000,len(gs))).tolist();bs=load(f'{folder}/bootstrap.json');assert indices==bs['indices'];vs=[a/n for a,n in gs];draws=[math.fsum(vs[i] for i in ix)/len(gs) for ix in indices]
        for a,b in zip(draws,bs['draws']):near(a,b,1e-10)
        s=dict(mean=math.fsum(vs)/len(vs),pooled=math.fsum(a for a,n in gs)/sum(n for a,n in gs),negative_groups=sum(v<0 for v in vs),low=quantile(draws,.025),high=quantile(draws,.975))
        for k,v in s.items():near(v,bs['summary'][k],1e-10);near(v,load(f'{folder}/summary.json')['summary'][k],1e-10)
        configs.append(s)
    outcome='PREFIX_GLYPH_TRANSFER_SUPPORTED' if all(s['mean']>.01 and s['low']>0 for s in configs) else 'PREFIX_CRITERION_NOT_MET';assert outcome==load('results/E1138/v1/summary.json')['outcome'];result=dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,lines=completed,suffix_events=events,exact_normalizations=normalizations,groups=groups_checked,paired_resamples=4000,max_event_residual=maxevent,max_line_residual=maxline,max_old_full_prefix_suffix_residual=maxfull,no_production_prefix_module_import=True,proper_complete_suffix=True,complete_full_line=False)
    save('results/E1138/audit.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
