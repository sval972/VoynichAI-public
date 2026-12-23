"""E036 independent source-count/probability/summary reconstruction; no production scorer import."""
import sys,math,time,traceback
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
from tools.verify_final_variant_prediction import choices as independent_old_counts
A='abcdefghijklmnopqrstuvxyz';OLD=('M2P','GLOBAL','BASE','LINE','MARKER');NEW=('POOL_LINE','POOL_MARKER','POOL_LINE_BASE','POOL_MARKER_BASE');K=OLD+NEW
COHORTS=('ZL|strict-v1|witness_matched','IT|strict-v1|witness_matched','ZL|uncertain-split-v1|spacing_matched','ZL|uncertain-join-v1|spacing_matched');PAN=('ALL_EVA','STA_STANDALONE')
CONTRASTS=(('M2P','POOL_LINE'),('BASE','POOL_LINE'),('LINE','POOL_LINE'),('POOL_MARKER','POOL_LINE'),('POOL_LINE','POOL_LINE_BASE'),('POOL_MARKER','POOL_MARKER_BASE'),('POOL_MARKER_BASE','POOL_LINE_BASE'))
N=0;ERR=0.
def eq(a,b):
 global N,ERR
 if isinstance(a,float) or isinstance(b,float):
  N+=1;ERR=max(ERR,abs(a-b));assert math.isclose(a,b,abs_tol=1e-11,rel_tol=1e-11),(a,b)
 elif isinstance(a,dict):
  assert set(a)==set(b),(set(a)^set(b))
  for k in a:eq(a[k],b[k])
 elif isinstance(a,(list,tuple)):
  assert len(a)==len(b)
  for x,y in zip(a,b):eq(x,y)
 else:assert a==b,(a,b)

def summary(rows):
 fs=[]
 for g in sorted(set(r['folio_group'] for r in rows)):
  rr=[r for r in rows if r['folio_group']==g];c=sum(len(r['token']) for r in rr);bits={k:math.fsum(r['losses'][k] for r in rr) for k in K}
  fs.append(dict(folio_group=g,fold=rr[0]['fold'],tokens=len(rr),characters=c,bits=bits,bpc={k:bits[k]/c for k in K}))
 chars=sum(f['characters'] for f in fs);means={k:math.fsum(f['bpc'][k] for f in fs)/len(fs) for k in K};folds={}
 for fold in range(5):
  ff=[f for f in fs if f['fold']==fold];folds[str(fold)]={k:math.fsum(f['bpc'][k] for f in ff)/len(ff) for k in K}
 ct={}
 for a,b in CONTRASTS:
  subsets={}
  for label in ['affected','seen','unseen']:
   rr=[r for r in rows if r['affected'] and (label=='affected' or (label=='seen' and r['seen_base']) or (label=='unseen' and not r['seen_base']))]
   subsets[label]=dict(tokens=len(rr),saved_bits=math.fsum(r['losses'][a]-r['losses'][b] for r in rr))
  ct[a+'->'+b]=dict(mean_gain=means[a]-means[b],positive_folds=sum(f[a]>f[b] for f in folds.values()),negative_folds=[int(i) for i,f in folds.items() if f[a]<f[b]],negative_folios=[f['folio_group'] for f in fs if f['bpc'][a]<f['bpc'][b]],subsets=subsets)
 return dict(tokens=len(rows),characters=chars,loci=len(set(r['locus_id'] for r in rows)),folio_count=len(fs),folios=fs,mean_folio_bpc=means,weighted_bpc={k:math.fsum(f['bits'][k] for f in fs)/chars for k in K},fold_mean_bpc=folds,contrasts=ct)

def verify():
 start=time.perf_counter();prior=prior_checks();out=ROOT/'results/E036/v1';d=load(out/'results.json');reg=load('data/metadata/E036_preregistration.json');assert d['status']=='complete'
 assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert reg['frozen_utc']<d['provenance']['created_utc'] and not reg['new_pooling_outcomes_inspected']
 for p,h in d['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in d['artifacts'].items():assert sha(out/p)==h,p
 assert load('results/E032/v1/validation.json')['status']=='pass'
 raw=readgz('results/E030/v1/records.jsonl.gz');members=load('results/E030/v1/memberships.json');folds=load('data/metadata/E005_development_folds.json')['folds'];splits=load('data/metadata/folio_split.json');maps=load('results/E008/v1/mapping_inventory.json');configs={};count=0;compat={}
 for ci,cohort in enumerate(COHORTS):
  source,policy,_=cohort.split('|');loci=set(members[cohort]);rr=[r for r in raw if r['view']==source+'|'+policy and r['locus_id'] in loci];assert len(rr)==len(loci);events={};rules=maps[source]['scoped_rules'];inverse={r['code']:r['spelling'] for r in rules}
  for r in rr:
   assert r['split']=='train' and splits[r['folio_group']]['split']=='train' and r['page'] in splits[r['folio_group']]['pages']
   for i,w in enumerate(r['tokens']):
    base=w[:-1];key=source,base
    if key not in compat:
     spans=[independent_encode(base+c,rules) for c in 'rm'];codes=[[x['code'] for x in ss] for ss in spans]
     for c,cc in zip('rm',codes):assert ''.join(inverse[u] for u in cc)==base+c
     compat[key]=codes[0][:-1]==codes[1][:-1] and all(ss[-1]['start']==len(base) and inverse[ss[-1]['code']]==c for ss,c in zip(spans,'rm'))
    role='first' if i==0 else 'last' if i==len(r['tokens'])-1 else 'interior';reasons=(['empty_base'] if not base else [])+(['first_or_only_position'] if role=='first' else []);uid=f"{r['view']}|{r['locus_id']}|{i}";assert uid not in events
    events[uid]=dict(id=uid,locus_id=r['locus_id'],token_index=i,folio_group=r['folio_group'],fold=folds[r['folio_group']],token=w,base=base,ending=w[-1],line_role=role,paragraph_role='marked_end' if r['paragraph_end'] else 'unmarked_unknown',exclusions={'ALL_EVA':reasons,'STA_STANDALONE':reasons+([] if compat[key] else ['incompatible_units'])})
  allrows=[]
  for fold in range(5):
   fit=[e for e in events.values() if e['fold']!=fold];ev={u:e for u,e in events.items() if e['fold']==fold};fitg=sorted({e['folio_group'] for e in fit});evg=sorted({e['folio_group'] for e in ev.values()});assert not set(fitg)&set(evg)
   oldfit=readgz(f'results/E032/v1/fit_{ci}_{fold}.jsonl.gz')[0];snap=readgz(out/f'fit_{ci}_{fold}.jsonl.gz');assert len(snap)==1;snap=snap[0];expected=dict(cohort=cohort,fold=fold,fit_groups=fitg,evaluation_groups=evg,choices={},pooled_rates={});tables={}
   for panel in PAN:
    cs,_=independent_old_counts(fit,panel);eq(cs,oldfit['choices'][panel]);selected=[e for e in fit if not e['exclusions'][panel] and e['ending'] in 'rm'];g=Counter(e['ending'] for e in selected);pool={};cells={};rates={};qg=(g['m']+.5)/(sum(g.values())+1)
    for kind,field in [('LINE','line_role'),('MARKER','paragraph_role')]:
     ps=defaultdict(Counter);bs=defaultdict(Counter)
     for e in selected:ps[e[field]][e['ending']]+=1;bs[e['base'],e[field]][e['ending']]+=1
     pool[kind]={z:dict(c) for z,c in sorted(ps.items())};cells[kind]=[dict(base=b,value=z,counts=dict(c)) for (b,z),c in sorted(bs.items())];rates[kind]={z:(c.get('m',0)+20*qg)/(sum(c.values())+20) for z,c in ps.items()}
     tables[panel,kind]=(qg,ps,bs)
    capacity={}
    for kind in ['LINE','MARKER']:
     capacity['POOL_'+kind]=1+len(pool[kind]);capacity['POOL_'+kind+'_BASE']=1+len(pool[kind])+len(cells[kind])
    expected['choices'][panel]=dict(global_counts=dict(g),pools=pool,cells=cells,choice_rows=capacity);expected['pooled_rates'][panel]=rates
   eq(expected,snap)
   oldrows={(r['panel'],r['id']):r for r in readgz(f'results/E032/v1/scores_{ci}_{fold}.jsonl.gz')};rows=readgz(out/f'scores_{ci}_{fold}.jsonl.gz');assert len(rows)==len(oldrows)==len(ev)*2;seen=set()
   for r in rows:
    key=r['panel'],r['id'];assert key not in seen;seen.add(key);old=oldrows[key];e=ev[r['id']];panel=r['panel']
    for k in ['id','locus_id','token_index','folio_group','fold','token','base','ending','line_role','paragraph_role']:eq(e[k],r[k])
    assert r['configuration']==cohort+'|'+panel;assert r['eligible']==(not e['exclusions'][panel]);assert r['affected']==(r['eligible'] and e['ending'] in 'rm');assert r['seen_base']==(e['base'] in oldfit['choices'][panel]['base_counts'])
    qs={}
    for kind,role in [('LINE',e['line_role']),('MARKER',e['paragraph_role'])]:
     qg,ps,bs=tables[panel,kind];c=ps.get(role,{});qp=(c.get('m',0)+20*qg)/(sum(c.values())+20);c=bs.get((e['base'],role),{});qs['POOL_'+kind]=qp;qs['POOL_'+kind+'_BASE']=(c.get('m',0)+20*qp)/(sum(c.values())+20)
    eq(qs,r['choice_q']);losses=dict(old['losses']);actual={};final=old['baseline_final_distribution'];pair=final[A.index('r')]+final[A.index('m')]
    for k,q in qs.items():
     assert 0<q<1;pp=list(final)
     if r['eligible']:pp[A.index('r')]=pair*(1-q);pp[A.index('m')]=pair*q
     eq(math.fsum(pp),1.);eq(pp[A.index('r')]+pp[A.index('m')],pair)
     for i,c in enumerate(A):
      if c not in 'rm':assert pp[i]==final[i]
     actual[k]=pp[A.index(e['ending'])];losses[k]=-math.fsum(math.log2(p) for p in old['baseline_character_probabilities'][:-1]+[actual[k]])
    eq(actual,r['actual_final_probabilities']);eq(losses,r['losses']);count+=1
   assert seen==set(oldrows);allrows.extend(rows)
  for panel in PAN:
   rows=[r for r in allrows if r['panel']==panel];key=cohort+'|'+panel;configs[key]=dict(original=summary(rows),omitting_known_raised=summary([r for r in rows if r['locus_id']!='f85r1.12']))
  print('independently verified cohort',ci+1,flush=True)
 eq(configs,d['configurations']);assert count==d['score_rows'];gates={}
 for s in ('ZL','IT'):
  ct=configs[s+'|strict-v1|witness_matched|ALL_EVA']['original']['contrasts'];pooled=all(ct[x+'->POOL_LINE']['mean_gain']>0 for x in ['M2P','BASE','LINE','POOL_MARKER']) and min(ct[x+'->POOL_LINE']['positive_folds'] for x in ['LINE','POOL_MARKER'])>=4;inc=ct['POOL_LINE->POOL_LINE_BASE'];gates[s]=dict(pooled_transfer=pooled,incremental_base=inc['mean_gain']>0 and inc['positive_folds']>=4)
 eq(dict(primary_gates=gates,pooled_transfer=all(x['pooled_transfer'] for x in gates.values()),incremental_base=all(x['incremental_base'] for x in gates.values())),d['decision'])
 return dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),score_rows=count,added_probabilities_and_losses=4*count,fit_panel_snapshots=40,numeric_checks=N,maximum_absolute_difference=ERR,prior_unique_hash_checks=len(prior),baseline_audit='E032 verified inputs reused by hash; no M2P refit',main_holdout_used=False,seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_pooled_layout.py'))
if __name__=='__main__':
 try:
  result=verify();p=ROOT/'results/E036/v1/validation.json'
  if not p.exists():dump(p,result)
  print(result)
 except Exception:
  dump(ROOT/'logs'/('E036_verification_failure_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json'),dict(traceback=traceback.format_exc()));raise
