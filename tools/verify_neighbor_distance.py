"""Independent source-window, count-table and rational-probability replay for E107."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,json,hashlib,math,re
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
OUT=root/'results/E107/v1';assert not (OUT/'validation.json').exists();reg=load('data/metadata/E107_preregistration.json');start=load(OUT/'started.json');assert reg['frozen_utc']<start['created_utc'] and start['registration_sha256']==sha('data/metadata/E107_preregistration.json')
for p,h in {**reg['input_hashes'],**start['code_hashes'],**load(OUT/'completed.json')['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
MODELS=['CTX','A','R','AR'];PAIRS=[('CTX','A'),('R','A'),('CTX','R'),('CTX','AR'),('A','AR'),('R','AR')]
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def close(a,b):assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-10),(a,b)
def basecounts(rows):
 vocab=sorted({r['y'] for r in rows});ids={v:i+1 for i,v in enumerate(vocab)};A=len(vocab)+1;u=Counter();c=defaultdict(Counter);x=defaultdict(Counter)
 for r in rows:t=ids[r['y']];u[t]+=1;c[tuple(r['c'])][t]+=1;x[r['x'],tuple(r['c'])][t]+=1
 snap=dict(vocabulary=vocab,alphabet_with_unknown=A,fitting_examples=len(rows),outcome_counts=[u[t] for t in range(A)],controls=[dict(c=list(k),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for k,v in sorted(c.items())],edges=[dict(x=a,c=list(k),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (a,k),v in sorted(x.items())],nominal_parameters=dict(U=A-1,CTX_extra=len(c)*(A-1),EDGE_extra=len(x)*(A-1)))
 return snap,ids,u,c,x

def rows_for(windows,yunit,lag=False):
 rr=[]
 for wi,w in enumerate(windows):
  for j in ([2,3] if lag else [1,2,3]):
   row=dict(window_index=wi,position=j-1,x=w[j-1][-1],y=w[j][0],c=[min(3,len(w[j-1])),min(3,len(w[j])),j-1])
   if lag:row.update(a=w[j-1][-1]==yunit,r=w[j-2][-1]==yunit)
   rr.append(row)
 return rr

def summarycheck(s,rr):
 for part in ['ALL','KNOWN']:
  x=[r for r in rr if part=='ALL' or r['known_target']];n=len(x);assert s[part]['n']==n
  for m in MODELS:close(s[part]['loss'][m],math.fsum(r['bits'][m] for r in x)/n if n else None)
  for a,b in PAIRS:close(s[part]['gains'][a+'_minus_'+b],math.fsum(r['bits'][a]-r['bits'][b] for r in x)/n if n else None)
raw=defaultdict(list)
with (root/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
 for line in f:
  r=json.loads(line)
  if r['split']!='train' or r['source_id'] not in ['IT','ZL']:continue
  if not r['line_analysis_exclusions']:raw[r['source_id']].append(r)
maps=load('results/E008/v1/mapping_inventory.json');nfits=npred=ndist=npool=0;exposure=load(OUT/'exposure.json');assert not exposure['main_holdout_used']
for name,folder in zip(reg['source_names'],reg['source_folders']):
 witness,unit=name.split('_');dest=OUT/name;expected=[];cache={};rules=maps[witness]['scoped_rules'];yy,qq=('y','q') if unit=='EVA' else (next(r['code'] for r in rules if r['spelling']=='y'),next(r['code'] for r in rules if r['spelling']=='q'))
 for r in sorted(raw[witness],key=lambda r:r['locus_id']):
  for offset in range(0,len(r['strict_tokens'])-3,4):
   text=r['strict_tokens'][offset:offset+4];units=[]
   for t in text:
    if t not in cache:cache[t]=list(t) if unit=='EVA' else [p['code'] for p in independent_encode(t,rules)]
    units.append(cache[t])
   expected.append(dict(segment_id=r['locus_id'],group_id=r['folio_group'],start=offset,content=text,units=units))
 pool=readgz(dest/'pool.jsonl.gz');assert pool==expected;npool+=len(pool);without=[{k:v for k,v in r.items() if k!='units'} for r in pool];fprint=digest(without);assert fprint==load(f'results/E015/v1/{witness}_strict-v1/family.json')['fingerprint'];public=[dict(segment_id=r['segment_id'],group_id=r['group_id'],start=r['start'],content_sha256=digest(r['content'])) for r in pool];assert public==readgz(f'results/E015/v1/{witness}_strict-v1/candidate_windows.jsonl.gz');folds=load(f'results/E017/v1/{witness}_strict-v1/folds.json');assert all(load('data/metadata/E005_development_folds.json')['folds'][g]==f for g,f in folds.items());ds=readgz(dest/'draws.jsonl.gz');assert ds==readgz(f'results/E017/v1/{witness}_strict-v1/draws.jsonl.gz');oldmodels=[r for r in readgz(folder+'/models.jsonl.gz') if r['budget']==512];oldpred=[r for r in readgz(folder+'/predictions.jsonl.gz') if r['budget']==512];trainings=readgz(dest/'training.jsonl.gz');ms=readgz(dest/'models.jsonl.gz');ps=readgz(dest/'predictions.jsonl.gz');sc=readgz(dest/'scores.jsonl.gz');assert len(ds)==len(ms)==len(ps)==len(sc)==len(trainings)==80;allrows=[];checks=0;support=dict(q_absent_fits=0,unseen_cells={m:0 for m in MODELS[1:]})
 for d,om,op,trr,m,p,s in zip(ds,oldmodels,oldpred,trainings,ms,ps,sc):
  key=dict(fold=d['fold'],repetition=d['repetition'],budget=512)
  for z in [om,op,trr,m,p,s]:assert all(z[k]==v for k,v in key.items())
  ti=d['fitting_512'];ei=d['evaluation'];assert len(ti)==len(set(ti))==512 and len(ei)==len(set(ei))==64;fg={pool[i]['group_id'] for i in ti};eg={pool[i]['group_id'] for i in ei};assert not fg&eg and all(folds[g]!=d['fold'] for g in fg) and all(folds[g]==d['fold'] for g in eg);tw=[pool[i]['units'] for i in ti];ew=[pool[i]['units'] for i in ei];assert basecounts(rows_for(tw,yy))[0]==om['model'];assert rows_for(ew,yy)==op['examples'];tr=rows_for(tw,yy,True);ev=rows_for(ew,yy,True);assert tr==trr['rows'];snap,ids,unigram,context,_=basecounts(tr);qid=ids.get(qq);A=len(ids)+1;N=len(tr);assert N==1024;bc={name:defaultdict(Counter) for name in MODELS[1:]}
  for row in tr:
   for model,flags in [('A',(row['a'],)),('R',(row['r'],)),('AR',(row['a'],row['r']))]:bc[model][tuple(row['c']),flags][ids[row['y']]]+=1
  expectedmodel=dict(q_unit=qq,q_target_id=qid,base=snap,cells={model:[dict(c=list(c),flags=list(f),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (c,f),v in sorted(cells.items())] for model,cells in bc.items()});assert expectedmodel==m['model'];support['q_absent_fits']+=qid is None;cachep={};seen=set();rr=[]
  def probability(t,e):
   c=tuple(e['c']);k=(t,c,e['a'],e['r'])
   if k not in cachep:
    u=Fraction(2*unigram[t]+1,2*N+A);base=(context.get(c,{}).get(t,0)+20*u)/(sum(context.get(c,{}).values())+20);pp={'CTX':base}
    if qid is None:pp={model:base for model in MODELS}
    else:
     uq=Fraction(2*unigram[qid]+1,2*N+A);pq=(context.get(c,{}).get(qid,0)+20*uq)/(sum(context.get(c,{}).values())+20)
     for model,flags in [('A',(e['a'],)),('R',(e['r'],)),('AR',(e['a'],e['r']))]:
      cell=bc[model].get((c,flags),{});z=(cell.get(qid,0)+20*pq)/(sum(cell.values())+20);pp[model]=z if t==qid else (1-z)*base/(1-pq)
    cachep[k]=pp
   return cachep[k]
  assert len(p['rows'])==len(ev)==128
  for e,row in zip(ev,p['rows']):
   t=ids.get(e['y'],0);expectedrow={**key,**e,'target_id':t,'known_target':t!=0};assert set(row)==set(expectedrow)|{'probabilities','bits'}
   for k,v in expectedrow.items():assert row[k]==v
   pp=probability(t,e);bits={k:-math.log2(float(v)) for k,v in pp.items()}
   for k in MODELS:close(row['probabilities'][k],float(pp[k]));close(row['bits'][k],bits[k])
   if qid is not None:
    qp=probability(qid,e)
    for k in MODELS[1:]:assert pp[k]/pp['CTX']==(qp[k]/qp['CTX'] if t==qid else (1-qp[k])/(1-qp['CTX']))
   cc=(tuple(e['c']),e['a'],e['r'])
   if cc not in seen:
    distribution=[probability(t,e) for t in range(A)]
    for k in MODELS:assert sum(z[k] for z in distribution)==1 and all(0<z[k]<1 for z in distribution)
    seen.add(cc);checks+=1
   for model,flags in [('A',(e['a'],)),('R',(e['r'],)),('AR',(e['a'],e['r']))]:support['unseen_cells'][model]+=(tuple(e['c']),flags) not in bc[model]
   rr.append({**expectedrow,'bits':bits})
  summarycheck(s['summary'],rr);allrows+=rr;nfits+=1;npred+=len(rr)
 ss=load(dest/'summary.json');assert ss==load(OUT/'summary.json')[name];summarycheck(ss['overall'],allrows)
 for f in range(5):summarycheck(ss['folds'][str(f)],[r for r in allrows if r['fold']==f])
 assert ss['positive_draws']=={g:sum(s['summary']['ALL']['gains'][g]>0 for s in sc) for g in ss['positive_draws']};assert ss['distribution_checks']==checks and ss['support']==support and ss['pool_fingerprint']==fprint and ss['pool_windows']==len(pool);assert ss['y_unit']==yy and ss['q_unit']==qq;ndist+=checks;ex=exposure['sources'][name];assert ex['folio_groups']==sorted({r['group_id'] for r in pool}) and ex['source_split']=='train' and ex['policy']=='strict-v1' and ex['unit']==unit and ex['draws']==80 and ex['fitting_boundaries_per_draw']==1024 and ex['evaluation_boundaries_per_draw']==128
 print(name,'verified',flush=True)
prior=prior_checks();nt=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fits=nfits,boundary_predictions=npred,probabilities=4*npred,full_distribution_checks=ndist,pool_windows=npool,tests=nt,prior_unique_hash_checks=len(prior),main_holdout_used=False));print(load(OUT/'validation.json'))
