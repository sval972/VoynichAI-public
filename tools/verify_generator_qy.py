"""Independent complete count/rational replay for the E108 fixed trajectories."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,hashlib,math,json,random,re
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
OUT=root/'results/E108/v1';assert not (OUT/'validation.json').exists();reg=load('data/metadata/E108_preregistration.json');start=load(OUT/'started.json');assert reg['frozen_utc']<start['created_utc'] and start['registration_sha256']==sha('data/metadata/E108_preregistration.json')
for p,h in {**reg['input_hashes'],**start['code_hashes'],**load(OUT/'completed.json')['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
MODELS=['CTX','A','R','AR'];PAIRS=[('CTX','A'),('R','A'),('CTX','R'),('CTX','AR'),('A','AR'),('R','AR')]
def close(a,b):assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-10),(a,b)
def rows(pool,ii,yy):
 out=[]
 for wi,i in enumerate(ii):
  w=pool[i]['units']
  for j in [2,3]:out.append(dict(window_index=wi,position=j-1,x=w[j-1][-1],y=w[j][0],c=[min(3,len(w[j-1])),min(3,len(w[j])),j-1],a=w[j-1][-1]==yy,r=w[j-2][-1]==yy))
 return out

def summarycheck(s,rr):
 for part in ['ALL','KNOWN']:
  r=[x for x in rr if part=='ALL' or x['known_target']];n=len(r);assert s[part]['n']==n
  for k in MODELS:close(s[part]['loss'][k],math.fsum(x['bits'][k] for x in r)/n if n else None)
  for a,b in PAIRS:close(s[part]['gains'][a+'_minus_'+b],math.fsum(x['bits'][a]-x['bits'][b] for x in r)/n if n else None)
mp=load('results/E008/v1/mapping_inventory.json');pools={};metadata={};maps_equal={};poolcount=0
for source,paths in reg['sources'].items():
 variant,seed=source.rsplit('_',1);seed=int(seed);lines=Path(paths['text']).read_text().splitlines();assert len(lines)==1199;group=f'generator_seed_{seed}' if variant=='BASE' else f'generator_no_special_seed_{seed}';expected=[]
 for i,line in enumerate(lines,1):
  words=line.split()
  for j in range(len(words)//4):expected.append(dict(segment_id=str(i),group_id=group,start=4*j,content=words[4*j:4*j+4]))
 assert expected==load(paths['pool']);metadata[source]=dict(lines=1199,windows=len(expected),group_id=group,internal_seed_influence_retained=True)
 for unit in ['EVA','STA_IT','STA_ZL']:
  cache={};converted=[]
  for r in expected:
   for t in r['content']:
    if t not in cache:cache[t]=list(t) if unit=='EVA' else [x['code'] for x in independent_encode(t,mp[unit.split('_')[1]]['scoped_rules'])]
   converted.append({**r,'units':[cache[t] for t in r['content']]})
  assert converted==readgz(OUT/(source+'_'+unit+'_pool.jsonl.gz'));pools[source,unit]=converted;poolcount+=len(converted)
 maps_equal[source]=pools[source,'STA_IT']==pools[source,'STA_ZL']
assert metadata==load(OUT/'source_metadata.json');nfits=npred=ndist=0;root_summary=load(OUT/'summary.json')
for name,ss in root_summary.items():
 variant=ss['variant'];fitseed=ss['fit_seed'];evseed=ss['evaluation_seed'];unit=ss['unit'];assert variant in ['BASE','NO_SPECIAL'] and {fitseed,evseed}=={19,55} and unit in ['EVA','STA_IT','STA_ZL'];tp=pools[f'{variant}_{fitseed}',unit];ep=pools[f'{variant}_{evseed}',unit];assert tp[0]['group_id']!=ep[0]['group_id'];assert ss['fit_source_group']==tp[0]['group_id'] and ss['evaluation_source_group']==ep[0]['group_id'];yy,qq=('y','q') if unit=='EVA' else ('A2','D1');assert ss['y_unit']==yy and ss['q_unit']==qq;dest=OUT/name;ds=readgz(dest/'draws.jsonl.gz');ms=readgz(dest/'models.jsonl.gz');ps=readgz(dest/'predictions.jsonl.gz');sc=readgz(dest/'scores.jsonl.gz');assert len(ds)==len(ms)==len(ps)==len(sc)==16;allrows=[];support=dict(q_absent_fits=0,unseen_cells={m:0 for m in MODELS[1:]});checks=0
 for rep,(d,m,p,s) in enumerate(zip(ds,ms,ps,sc)):
  assert d['repetition']==m['repetition']==p['repetition']==s['repetition']==rep
  for role,pool,budget in [('fit',tp,512),('evaluation',ep,64)]:
   namespace=f'E108-v1|{variant}|{fitseed}|{evseed}|{rep}|{role}';seed=int.from_bytes(hashlib.sha256(namespace.encode()).digest()[:16],'big');ii=sorted(random.Random(seed).sample(range(len(pool)),budget));assert d[role]==dict(namespace=namespace,seed=seed,indices=ii)
  tr=rows(tp,d['fit']['indices'],yy);ev=rows(ep,d['evaluation']['indices'],yy);N=len(tr);assert N==1024;vocab=sorted({r['y'] for r in tr});ids={v:i+1 for i,v in enumerate(vocab)};A=len(vocab)+1;qid=ids.get(qq);u=Counter();c=defaultdict(Counter);x=defaultdict(Counter);bc={model:defaultdict(Counter) for model in MODELS[1:]}
  for r in tr:
   t=ids[r['y']];cc=tuple(r['c']);u[t]+=1;c[cc][t]+=1;x[r['x'],cc][t]+=1
   for model,ff in [('A',(r['a'],)),('R',(r['r'],)),('AR',(r['a'],r['r']))]:bc[model][cc,ff][t]+=1
  base=dict(vocabulary=vocab,alphabet_with_unknown=A,fitting_examples=N,outcome_counts=[u[t] for t in range(A)],controls=[dict(c=list(k),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for k,v in sorted(c.items())],edges=[dict(x=a,c=list(k),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (a,k),v in sorted(x.items())],nominal_parameters=dict(U=A-1,CTX_extra=len(c)*(A-1),EDGE_extra=len(x)*(A-1)));snapshot=dict(q_unit=qq,q_target_id=qid,base=base,cells={model:[dict(c=list(k),flags=list(f),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (k,f),v in sorted(cells.items())] for model,cells in bc.items()});assert m['model']==snapshot;support['q_absent_fits']+=qid is None;cachep={};seen=set();replayed=[]
  def probs(t,e):
   cc=tuple(e['c']);key=(t,cc,e['a'],e['r'])
   if key not in cachep:
    un=Fraction(2*u[t]+1,2*N+A);ctx=(c.get(cc,{}).get(t,0)+20*un)/(sum(c.get(cc,{}).values())+20);pp={'CTX':ctx}
    if qid is None:pp={model:ctx for model in MODELS}
    else:
     uq=Fraction(2*u[qid]+1,2*N+A);cq=(c.get(cc,{}).get(qid,0)+20*uq)/(sum(c.get(cc,{}).values())+20)
     for model,ff in [('A',(e['a'],)),('R',(e['r'],)),('AR',(e['a'],e['r']))]:
      cell=bc[model].get((cc,ff),{});z=(cell.get(qid,0)+20*cq)/(sum(cell.values())+20);pp[model]=z if t==qid else (1-z)*ctx/(1-cq)
    cachep[key]=pp
   return cachep[key]
  assert len(ev)==len(p['rows'])==128
  for e,r in zip(ev,p['rows']):
   t=ids.get(e['y'],0);expected={**e,'repetition':rep,'target_id':t,'known_target':t!=0};assert set(r)==set(expected)|{'probabilities','bits'}
   for k,v in expected.items():assert r[k]==v
   pp=probs(t,e);bits={k:-math.log2(float(v)) for k,v in pp.items()}
   for k in MODELS:close(r['probabilities'][k],float(pp[k]));close(r['bits'][k],bits[k])
   if qid is not None:
    qp=probs(qid,e)
    for k in MODELS[1:]:assert pp[k]/pp['CTX']==(qp[k]/qp['CTX'] if t==qid else (1-qp[k])/(1-qp['CTX']))
   key=tuple(e['c']),e['a'],e['r']
   if key not in seen:
    dd=[probs(t,e) for t in range(A)]
    for k in MODELS:assert sum(z[k] for z in dd)==1 and all(0<z[k]<1 for z in dd)
    seen.add(key);checks+=1
   for model,ff in [('A',(e['a'],)),('R',(e['r'],)),('AR',(e['a'],e['r']))]:support['unseen_cells'][model]+=(tuple(e['c']),ff) not in bc[model]
   replayed.append({**expected,'bits':bits})
  summarycheck(s['summary'],replayed);allrows+=replayed;nfits+=1;npred+=len(replayed)
 assert ss==load(dest/'summary.json');summarycheck(ss['overall'],allrows);assert ss['positive_draws']=={g:sum(s['summary']['ALL']['gains'][g]>0 for s in sc) for g in ss['positive_draws']};assert ss['support']==support and ss['distribution_checks']==checks;ndist+=checks;print(name,'verified',flush=True)
assert len(root_summary)==12;native=load('results/E107/v1/summary.json');contrasts=load(OUT/'contrasts.json');assert len(contrasts)==16;keys=set()
for row in contrasts:
 n=native[row['native']];s=root_summary[row['generator']];expectedunit='EVA' if row['native'].endswith('EVA') else 'STA_'+row['native'].split('_')[0];assert s['unit']==expectedunit;keys.add((row['native'],row['generator']))
 for g,v in row['native_minus_generator'].items():close(v,n['overall']['ALL']['gains'][g]-s['overall']['ALL']['gains'][g])
assert len(keys)==16;prior=prior_checks();nt=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fits=nfits,boundary_predictions=npred,probabilities=4*npred,full_distribution_checks=ndist,pool_windows=poolcount,tests=nt,prior_unique_hash_checks=len(prior),main_holdout_used=False,STA_pools_identical=maps_equal,contrasts=16));print(load(OUT/'validation.json'))
