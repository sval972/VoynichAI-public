from pathlib import Path
from datetime import datetime,timezone
import sys,math,subprocess
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.corpus.atomic_units import UnitMap
from src.statistics.neighbor_distance import lag_examples,NeighborPredictor,MODELS,flag
from src.statistics.trajectory_sampling import trajectory_draw
PAIRS=[('CTX','A'),('R','A'),('CTX','R'),('CTX','AR'),('A','AR'),('R','AR')]
def summary(rows):
 ss={}
 for part in ['ALL','KNOWN']:
  rr=[r for r in rows if part=='ALL' or r['known_target']];n=len(rr);ss[part]=dict(n=n,loss={m:math.fsum(r['bits'][m] for r in rr)/n if n else None for m in MODELS},gains={a+'_minus_'+b:math.fsum(r['bits'][a]-r['bits'][b] for r in rr)/n if n else None for a,b in PAIRS})
 return ss
reg=load('data/metadata/E108_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
OUT=root/'results/E108/v1';assert not OUT.exists();cp=subprocess.run([sys.executable,'-m','unittest','tests.test_trajectory_sampling','tests.test_neighbor_distance','tests.test_matched_prediction','tests.test_qy_compression','-v'],capture_output=True,text=True,check=True);OUT.mkdir(parents=True);(OUT/'tests.txt').write_text(cp.stdout+cp.stderr,encoding='utf-8');dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E108_preregistration.json'),code_hashes={p:sha(p) for p in ['src/statistics/trajectory_sampling.py','tests/test_trajectory_sampling.py','tools/run_generator_qy.py']}));allsummary={};pools={};metadata={}
for source,paths in reg['sources'].items():
 lines=Path(paths['text']).read_text().splitlines();assert len(lines)==1199;pool=load(paths['pool']);expected=[];group=pool[0]['group_id']
 for i,line in enumerate(lines,1):
  words=line.split()
  for start in range(0,len(words)-3,4):expected.append(dict(segment_id=str(i),group_id=group,start=start,content=words[start:start+4]))
 assert pool==expected;assert len({w['group_id'] for w in pool})==1;metadata[source]=dict(lines=1199,windows=len(pool),group_id=group,internal_seed_influence_retained=True)
 for unit in ['EVA','STA_IT','STA_ZL']:
  mapper=None if unit=='EVA' else UnitMap.read(root/'data/raw/E008_sources'/('STA-EvaT_def.bit' if unit=='STA_IT' else 'STA-Eva_def.bit'));cache={}
  for word in {t for line in lines for t in line.split()}:
   cache[word]=list(word) if mapper is None else mapper.encode(word)[0];assert (''.join(cache[word]) if mapper is None else mapper.decode(cache[word]))==word
  encoded=[{**r,'units':[cache[t] for t in r['content']]} for r in pool];pools[source,unit]=encoded;savegz(OUT/(source+'_'+unit+'_pool.jsonl.gz'),encoded)
for variant in ['BASE','NO_SPECIAL']:
 for fitseed,evseed in [(19,55),(55,19)]:
  for unit in ['EVA','STA_IT','STA_ZL']:
   name=f'{variant}_{fitseed}_to_{evseed}_{unit}';dest=OUT/name;dest.mkdir();tp=pools[f'{variant}_{fitseed}',unit];ep=pools[f'{variant}_{evseed}',unit];assert tp[0]['group_id']!=ep[0]['group_id'];yy,qq=('y','q') if unit=='EVA' else ('A2','D1')
   if unit!='EVA':
    mapping=load('results/E008/v1/mapping_inventory.json')[unit.split('_')[1]]['scoped_rules'];assert any(r['code']==yy and r['spelling']=='y' for r in mapping) and any(r['code']==qq and r['spelling']=='q' for r in mapping)
   models=[];predictions=[];scores=[];draws=[];allrows=[];checks=0;support=dict(q_absent_fits=0,unseen_cells={m:0 for m in MODELS[1:]})
   for rep in range(16):
    draw=dict(repetition=rep,fit=trajectory_draw(variant,fitseed,evseed,rep,'fit',len(tp),512),evaluation=trajectory_draw(variant,fitseed,evseed,rep,'evaluation',len(ep),64));draws.append(draw);tr=lag_examples([tp[i]['units'] for i in draw['fit']['indices']],yy);ev=lag_examples([ep[i]['units'] for i in draw['evaluation']['indices']],yy);assert len(tr)==1024 and len(ev)==128;m=NeighborPredictor(tr,qq);models.append(dict(repetition=rep,model=m.snapshot()));support['q_absent_fits']+=m.qid is None;seen=set();rows=[]
    for e in ev:
     t=m.base.ids.get(e['y'],0);pp=m.probabilities(t,e);cc=tuple(e['c']),e['a'],e['r']
     if cc not in seen:
      dd=[m.probabilities(t,e) for t in range(m.base.A)]
      for model in MODELS:assert abs(math.fsum(p[model] for p in dd)-1)<1e-12
      seen.add(cc);checks+=1
     for model in MODELS[1:]:support['unseen_cells'][model]+=(tuple(e['c']),flag(e,model)) not in m.cells[model]
     rows.append({**e,'repetition':rep,'target_id':t,'known_target':t!=0,'probabilities':pp,'bits':{k:-math.log2(v) for k,v in pp.items()}})
    predictions.append(dict(repetition=rep,rows=rows));scores.append(dict(repetition=rep,summary=summary(rows)));allrows+=rows
   ss=dict(overall=summary(allrows),positive_draws={a+'_minus_'+b:sum(s['summary']['ALL']['gains'][a+'_minus_'+b]>0 for s in scores) for a,b in PAIRS},support=support,distribution_checks=checks,variant=variant,fit_seed=fitseed,evaluation_seed=evseed,unit=unit,fit_source_group=tp[0]['group_id'],evaluation_source_group=ep[0]['group_id'],y_unit=yy,q_unit=qq)
   for filename,data in [('draws',draws),('models',models),('predictions',predictions),('scores',scores)]:savegz(dest/(filename+'.jsonl.gz'),data)
   dump(dest/'summary.json',ss);allsummary[name]=ss;print(name,ss['overall']['ALL']['gains'],flush=True)
native=load('results/E107/v1/summary.json');contrasts=[]
for name,n in native.items():
 unit='EVA' if name.endswith('EVA') else 'STA_'+name.split('_')[0]
 for config,s in allsummary.items():
  if s['unit']==unit:contrasts.append(dict(native=name,generator=config,native_minus_generator={g:n['overall']['ALL']['gains'][g]-s['overall']['ALL']['gains'][g] for g in n['overall']['ALL']['gains']},scope='Difference of means; distinct native-fold and generated-trajectory sampling, not paired documents'))
assert len(contrasts)==16;dump(OUT/'summary.json',allsummary);dump(OUT/'source_metadata.json',metadata);dump(OUT/'contrasts.json',contrasts);dump(OUT/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(root).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()}))
