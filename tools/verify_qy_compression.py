"""Independent rational-table replay of the fixed E106 probability restriction."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,math,re
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=root/'results/E106/v1';assert not (OUT/'validation.json').exists();reg=load('data/metadata/E106_preregistration.json');start=load(OUT/'started.json');assert reg['frozen_utc']<start['created_utc'];assert start['registration_sha256']==sha('data/metadata/E106_preregistration.json')
for p,h in {**reg['input_hashes'],**start['code_hashes'],**load(OUT/'completed.json')['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
NAMES=['CTX','EDGE','YEND','QY'];PAIRS=[('CTX','QY'),('QY','EDGE'),('CTX','YEND'),('QY','YEND'),('CTX','EDGE')];nfits=npred=ndist=0;maps=load('results/E008/v1/mapping_inventory.json')
def close(a,b):assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-10),(a,b)
def summary_check(saved,rr):
 for label in ['ALL','KNOWN']:
  r=[x for x in rr if label=='ALL' or x['known_target']];n=len(r);assert saved[label]['n']==n
  for k in NAMES:close(saved[label]['loss'][k],math.fsum(x['bits'][k] for x in r)/n if n else None)
  for a,b in PAIRS:close(saved[label]['gains'][a+'_minus_'+b],math.fsum(x['bits'][a]-x['bits'][b] for x in r)/n if n else None)
for name,folder in zip(reg['source_names'],reg['source_folders']):
 dest=OUT/name;oldmodels=[r for r in readgz(folder+'/models.jsonl.gz') if r['budget']==512];oldpred=[r for r in readgz(folder+'/predictions.jsonl.gz') if r['budget']==512];ms=readgz(dest/'models.jsonl.gz');ps=readgz(dest/'predictions.jsonl.gz');sc=readgz(dest/'scores.jsonl.gz');assert len(ms)==len(ps)==len(sc)==len(oldmodels)==len(oldpred)==80;yy,qq='y','q'
 if name.endswith('STA'):
  rules=maps[name.split('_')[0]]['scoped_rules'];yy=next(r['code'] for r in rules if r['spelling']=='y');qq=next(r['code'] for r in rules if r['spelling']=='q')
 allrows=[];support=dict(q_absent_fits=0,y_absent_fits=0,unseen_binary_evaluation=0);distributions=0
 for om,op,m,p,s in zip(oldmodels,oldpred,ms,ps,sc):
  key={k:om[k] for k in ['fold','repetition','budget']}
  for row in [op,m,p,s]:assert all(row[k]==v for k,v in key.items())
  snap=om['model'];vocab=snap['vocabulary'];A=len(vocab)+1;ids={t:i+1 for i,t in enumerate(vocab)};qid=ids.get(qq);unigram=Counter();context=defaultdict(Counter);full=defaultdict(Counter);binary=defaultdict(Counter);endings=set()
  for edge in snap['edges']:
   c=tuple(edge['c']);x=edge['x'];endings.add(x)
   for t,n in edge['outcomes']:unigram[t]+=n;context[c][t]+=n;full[x,c][t]+=n;binary[x==yy,c][t]+=n
  N=sum(unigram.values());assert N==1536;expected=dict(y_unit=yy,q_unit=qq,q_target_id=qid,base=snap,binary_cells=[dict(b=b,c=list(c),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (b,c),v in sorted(binary.items())]);assert m['model']==expected
  support['q_absent_fits']+=qid is None;support['y_absent_fits']+=yy not in endings;cache={};seen=set();replayed=[]
  def probability(t,c,x):
   k=(t,c,x)
   if k not in cache:
    u=Fraction(2*unigram[t]+1,2*N+A);ctx=(context.get(c,{}).get(t,0)+20*u)/(sum(context.get(c,{}).values())+20);edge=(full.get((x,c),{}).get(t,0)+20*ctx)/(sum(full.get((x,c),{}).values())+20);cell=binary.get((x==yy,c),{});bc=sum(cell.values());yend=(cell.get(t,0)+20*ctx)/(bc+20)
    if qid is None:qy=ctx
    else:
     uq=Fraction(2*unigram[qid]+1,2*N+A);baseq=(context.get(c,{}).get(qid,0)+20*uq)/(sum(context.get(c,{}).values())+20);newq=(cell.get(qid,0)+20*baseq)/(bc+20);qy=newq if t==qid else (1-newq)*ctx/(1-baseq)
    cache[k]=dict(CTX=ctx,EDGE=edge,YEND=yend,QY=qy)
   return cache[k]
  assert len(p['rows'])==len(op['examples'])==len(op['predictions'])==192
  for e,orig,row in zip(op['examples'],op['predictions'],p['rows']):
   t=ids.get(e['y'],0);c=tuple(e['c']);x=e['x'];b=x==yy;q=e['y']==qq;pp=probability(t,c,x);bits={k:-math.log2(float(v)) for k,v in pp.items()};expectedrow={**key,**e,'known_target':t!=0,'target_id':t,'b':b,'q':q}
   assert set(row)==set(expectedrow)|{'probabilities','bits'}
   for k,v in expectedrow.items():assert row[k]==v
   for k in NAMES:close(row['probabilities'][k],float(pp[k]));close(row['bits'][k],bits[k])
   for k in ['CTX','EDGE']:close(float(pp[k]),orig['probabilities'][k]);close(bits[k],orig['bits'][k])
   if qid is not None:
    qp=probability(qid,c,x);binaryratio=qp['QY']/qp['CTX'] if t==qid else (1-qp['QY'])/(1-qp['CTX']);assert pp['QY']/pp['CTX']==binaryratio
   cc=(b,c)
   if cc not in seen:
    d=[probability(t,c,x) for t in range(A)]
    for k in NAMES:assert sum(z[k] for z in d)==1 and all(0<z[k]<1 for z in d)
    seen.add(cc);distributions+=1
   support['unseen_binary_evaluation']+=cc not in binary;replayed.append({**expectedrow,'bits':bits})
  summary_check(s['summary'],replayed);allrows+=replayed;nfits+=1;npred+=len(replayed)
 ss=load(dest/'summary.json');assert ss==load(OUT/'summary.json')[name];summary_check(ss['overall'],allrows)
 for f in range(5):summary_check(ss['folds'][str(f)],[r for r in allrows if r['fold']==f])
 assert ss['positive_draws']=={g:sum(s['summary']['ALL']['gains'][g]>0 for s in sc) for g in ss['positive_draws']};assert ss['support']==support and ss['distribution_checks']==distributions;ndist+=distributions;assert ss['y_unit']==yy and ss['q_unit']==qq
 cells=load(dest/'cells.json');assert len(cells)==8
 for cell in cells:
  rr=[r for r in allrows if cell['partition']=='ALL' or r['known_target']];cc=[r for r in rr if r['b']==cell['b'] and r['q']==cell['q']];assert cell['n']==len(cc)
  for a,b in PAIRS:close(cell['contributions'][a+'_minus_'+b],math.fsum(r['bits'][a]-r['bits'][b] for r in cc)/len(rr))
 print(name,'verified',flush=True)
prior=prior_checks();nt=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fits=nfits,boundary_predictions=npred,probabilities=4*npred,full_distribution_checks=ndist,tests=nt,prior_unique_hash_checks=len(prior),main_holdout_used=False));print(load(OUT/'validation.json'))
