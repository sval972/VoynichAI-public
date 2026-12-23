"""Independent E032 verification. Does not import the E032 scorer or fitted models."""
import argparse,hashlib,json,math,sys,time,traceback
from collections import Counter,defaultdict
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.verify_unit_audit import independent_encode
A='abcdefghijklmnopqrstuvxyz';K=('M2P','GLOBAL','BASE','LINE','MARKER');PAN=('ALL_EVA','STA_STANDALONE')
COHORTS=('ZL|strict-v1|witness_matched','IT|strict-v1|witness_matched','ZL|uncertain-split-v1|spacing_matched','ZL|uncertain-join-v1|spacing_matched')
MAX_ERROR=0.;NUMERIC_CHECKS=0

def equal(a,b,path=''):
 global MAX_ERROR,NUMERIC_CHECKS
 if isinstance(a,float) or isinstance(b,float):
  MAX_ERROR=max(MAX_ERROR,abs(a-b));NUMERIC_CHECKS+=1
  assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11),(path,a,b)
 elif isinstance(a,dict):
  assert set(a)==set(b),(path,set(a)^set(b))
  for key in a:equal(a[key],b[key],path+'/'+str(key))
 elif isinstance(a,(list,tuple)):
  assert len(a)==len(b),(path,len(a),len(b))
  for i,(x,y) in enumerate(zip(a,b)):equal(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)

def baseline(words):
 u=Counter(''.join(words));tabs={k:defaultdict(Counter) for k in ('P','M1','M2','M1P','M2P')}
 for w in words:
  for i,c in enumerate(w):
   pos=(int(i==0),min(2,len(w)-i-1));prev=w[i-1] if i else '^';prev2=w[i-2] if i>1 else '^'
   keys={'P':pos,'M1':(prev,),'M2':(prev2,prev),'M1P':(prev,*pos),'M2P':(prev2,prev,*pos)}
   for k,key in keys.items():tabs[k][key][c]+=1
 snap=dict(alphabet=list(A),alpha=.5,backoff_strength=20,unigram=dict(u),context_counts={k:[dict(context=list(key),counts=dict(c)) for key,c in sorted(tab.items())] for k,tab in tabs.items()},vocabulary_sha256=hashlib.sha256(json.dumps(sorted(set(words)),separators=(',',':')).encode()).hexdigest(),vocabulary_types=len(set(words)),fitting_tokens=len(words),lexical_counts=dict(sorted(Counter(words).items())),mixture_weight=.5)
 cache={}
 def distribution(w,i):
  pos=(int(i==0),min(2,len(w)-i-1));prev=w[i-1] if i else '^';prev2=w[i-2] if i>1 else '^';key=(prev2,prev,*pos)
  if key not in cache:
   ps=[]
   for c in A:
    p=(u[c]+.5)/(sum(u.values())+.5*len(A))
    for name,ct in [('M1',(prev,)),('M1P',(prev,*pos)),('M2P',key)]:
     cell=tabs[name].get(ct,{});p=(cell.get(c,0)+20*p)/(sum(cell.values())+20)
    ps.append(p)
   equal(math.fsum(ps),1.);cache[key]=ps
  return cache[key]
 rows=1+sum(len(tabs[k]) for k in ('M1','M1P','M2P'));nz=len(u)+sum(len(c) for k in ('M1','M1P','M2P') for c in tabs[k].values())
 complexity=dict(context_rows_including_backoff=rows,nonzero_count_cells=nz,nominal_parameter_bound=rows*24,lexical_nonzero_cells=0,lexical_parameter_bound=0,total_nominal_parameter_bound=rows*24)
 return snap,distribution,complexity

def choices(events,panel):
 selected=[e for e in events if not e['exclusions'][panel] and e['ending'] in 'rm']
 g=Counter(e['ending'] for e in selected);b=defaultdict(Counter);line=defaultdict(Counter);mark=defaultdict(Counter)
 for e in selected:
  b[e['base']][e['ending']]+=1;line[e['base'],e['line_role']][e['ending']]+=1;mark[e['base'],e['paragraph_role']][e['ending']]+=1
 snap=dict(panel=panel,global_counts=dict(g),base_counts=dict(sorted(b.items())),line_counts=[dict(base=x,value=z,counts=dict(c)) for (x,z),c in sorted(line.items())],marker_counts=[dict(base=x,value=z,counts=dict(c)) for (x,z),c in sorted(mark.items())],choice_rows=dict(M2P=0,GLOBAL=1,BASE=1+len(b),LINE=1+len(b)+len(line),MARKER=1+len(b)+len(mark)),binary_conditional_row_bound=1+3*len(b))
 def prob(e):
  qg=(g['m']+.5)/(sum(g.values())+1);cell=b.get(e['base'],{});qb=(cell.get('m',0)+20*qg)/(sum(cell.values())+20)
  result={'GLOBAL':qg,'BASE':qb}
  for name,table,value in [('LINE',line,e['line_role']),('MARKER',mark,e['paragraph_role'])]:
   v=table.get((e['base'],value),{});result[name]=(v.get('m',0)+20*qb)/(sum(v.values())+20)
  return result
 return snap,prob

def independent_summary(rows):
 grouped=defaultdict(list)
 for r in rows:grouped[r['folio_group']].append(r)
 fs=[]
 for group,rr in sorted(grouped.items()):
  n=sum(map(lambda r:len(r['token']),rr));bits={k:math.fsum(r['losses'][k] for r in rr) for k in K}
  fs.append(dict(folio_group=group,fold=rr[0]['fold'],tokens=len(rr),characters=n,bits=bits,bpc={k:bits[k]/n for k in K}))
 means={k:math.fsum(f['bpc'][k] for f in fs)/len(fs) for k in K};folded={}
 for i in range(5):
  ff=[f for f in fs if f['fold']==i];folded[str(i)]={k:math.fsum(f['bpc'][k] for f in ff)/len(ff) for k in K}
 def sub(predicate):
  ss=[r for r in rows if r['affected'] and predicate(r)]
  return dict(occurrences=len(ss),line_ending_cells=dict(Counter(r['line_role']+'_'+r['ending'] for r in ss)),paragraph_ending_cells=dict(Counter(r['paragraph_role']+'_'+r['ending'] for r in ss)),bits_saved_vs_line={k:math.fsum(r['losses'][k]-r['losses']['LINE'] for r in ss) for k in K})
 chars=sum(f['characters'] for f in fs)
 return dict(tokens=len(rows),characters=chars,loci=len(set(r['locus_id'] for r in rows)),folio_count=len(fs),eligible_tokens=sum(r['eligible'] for r in rows),excluded_tokens=sum(not r['eligible'] for r in rows),exclusion_reasons=dict(Counter(x for r in rows for x in r['exclusions'][r['panel']])),folios=fs,fold_mean_bpc=folded,mean_folio_bpc=means,weighted_bpc={k:math.fsum(f['bits'][k] for f in fs)/chars for k in K},affected=sub(lambda r:True),seen_base=sub(lambda r:r['seen_base']),unseen_base=sub(lambda r:not r['seen_base']),gain_vs_line={k:means[k]-means['LINE'] for k in K},positive_line_vs_base_folds=sum(f['BASE']>f['LINE'] for f in folded.values()),negative_line_vs_base_folds=[int(i) for i,f in folded.items() if f['BASE']<f['LINE']])

def verify(out):
 start=time.perf_counter();old=prior_checks();d=load(out/'results.json');assert d['status']=='complete'
 for p,h in d['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in d['artifacts'].items():assert sha(out/p)==h,p
 reg=load('data/metadata/E032_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256']
 assert reg['frozen_utc']<d['provenance']['created_utc'] and not reg['new_prediction_outcomes_inspected']
 raw=readgz('results/E030/v1/records.jsonl.gz');members=load('results/E030/v1/memberships.json');folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');maps=load('results/E008/v1/mapping_inventory.json')
 cache={};allrows=[];count=0;baseline_characters=0
 for ci,cohort in enumerate(COHORTS):
  src,policy,_=cohort.split('|');loci=set(members[cohort]);rr=[r for r in raw if r['view']==src+'|'+policy and r['locus_id'] in loci]
  assert len(rr)==len(loci);events={};rules=maps[src]['scoped_rules'];inverse={r['code']:r['spelling'] for r in rules}
  for r in rr:
   assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
   for i,w in enumerate(r['tokens']):
    b=w[:-1];key=(src,b)
    if key not in cache:
     spans=[independent_encode(b+c,rules) for c in 'rm'];codes=[[s['code'] for s in ss] for ss in spans]
     for c,cc in zip('rm',codes):assert ''.join(inverse[u] for u in cc)==b+c
     cache[key]=codes[0][:-1]==codes[1][:-1] and all(ss[-1]['start']==len(b) and inverse[ss[-1]['code']]==c for ss,c in zip(spans,'rm'))
    role='first' if i==0 else 'last' if i==len(r['tokens'])-1 else 'interior';reasons=[]
    if len(w)==1:reasons.append('empty_base')
    if role=='first':reasons.append('first_or_only_position')
    uid=f"{r['view']}|{r['locus_id']}|{i}"
    assert uid not in events
    events[uid]=dict(id=uid,locus_id=r['locus_id'],token_index=i,folio_group=r['folio_group'],fold=folds[r['folio_group']],token=w,base=b,ending=w[-1],line_role=role,paragraph_role='marked_end' if r['paragraph_end'] else 'unmarked_unknown',standalone_compatible=cache[key],exclusions={'ALL_EVA':reasons,'STA_STANDALONE':reasons+([] if cache[key] else ['incompatible_units'])})
  for fold in range(5):
   fit=[r for r in rr if folds[r['folio_group']]!=fold];ev=[r for r in rr if folds[r['folio_group']]==fold]
   fitg=sorted(set(r['folio_group'] for r in fit));evg=sorted(set(r['folio_group'] for r in ev));assert not set(fitg)&set(evg)
   fit_events=[e for e in events.values() if e['fold']!=fold];evaluation={i:e for i,e in events.items() if e['fold']==fold}
   ss=readgz(out/f'fit_{ci}_{fold}.jsonl.gz');assert len(ss)==1;saved=ss[0]
   bs,dist,comp=baseline([w for r in fit for w in r['tokens']]);cs={p:choices(fit_events,p) for p in PAN}
   expected=dict(cohort=cohort,fold=fold,fit_groups=fitg,evaluation_groups=evg,fit_loci=sorted(r['locus_id'] for r in fit),evaluation_loci=sorted(r['locus_id'] for r in ev),baseline=bs,baseline_complexity=comp,choices={p:v[0] for p,v in cs.items()});equal(expected,saved,'fit')
   rows=readgz(out/f'scores_{ci}_{fold}.jsonl.gz');assert len(rows)==2*len(evaluation);seen=set()
   for row in rows:
    p=row['panel'];assert p in PAN;uid=row['id'];assert (p,uid) not in seen;seen.add((p,uid));e=evaluation[uid]
    equal(e,{k:row[k] for k in e},'event');assert row['configuration']==cohort+'|'+p
    w=e['token'];cp=[dist(w,i)[A.index(c)] for i,c in enumerate(w)];final=dist(w,len(w)-1);qs=cs[p][1](e)
    equal(cp,row['baseline_character_probabilities'],'characters');equal(final,row['baseline_final_distribution'],'final');equal(qs,row['choice_q'],'choice')
    eligible=not e['exclusions'][p];affected=eligible and w[-1] in 'rm';assert row['eligible']==eligible and row['affected']==affected
    assert row['seen_base']==(e['base'] in cs[p][0]['base_counts'])
    actual={'M2P':cp[-1]};losses={'M2P':-math.fsum(math.log2(x) for x in cp)}
    pair=final[A.index('r')]+final[A.index('m')]
    for k,q in qs.items():
     assert 0<q<1
     new=list(final)
     if eligible:new[A.index('r')]=pair*(1-q);new[A.index('m')]=pair*q
     equal(math.fsum(new),1.);equal(new[A.index('r')]+new[A.index('m')],pair)
     for c in set(A)-set('rm'):assert new[A.index(c)]==final[A.index(c)]
     actual[k]=new[A.index(w[-1])];losses[k]=-math.fsum(math.log2(x) for x in cp[:-1]+[actual[k]])
    equal(actual,row['actual_final_probabilities'],'actual');equal(losses,row['losses'],'loss');count+=1;baseline_characters+=len(w)
   assert seen=={(p,u) for p in PAN for u in evaluation};allrows.extend(rows)
  print('verified cohort',ci+1,flush=True)
 configurations={}
 for cohort in COHORTS:
  for p in PAN:
   key=cohort+'|'+p;configurations[key]=independent_summary([r for r in allrows if r['configuration']==key])
 equal(configurations,d['configurations'],'aggregates');assert count==d['score_rows']
 gates={}
 for s in ('ZL','IT'):
  z=configurations[s+'|strict-v1|witness_matched|ALL_EVA'];g=z['gain_vs_line'];gates[s]=dict(line_beats_base=g['BASE']>0,line_beats_m2p=g['M2P']>0,four_positive_folds=z['positive_line_vs_base_folds']>=4,line_beats_marker=g['MARKER']>0)
 equal(dict(primary_gates=gates,bounded_development_signal=all(v for z in gates.values() for v in z.values())),d['decision'],'decision')
 return dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),score_rows=count,baseline_observed_character_probabilities=baseline_characters,final_distributions=count,model_losses=5*count,source_base_compatibility_checks=len(cache),numeric_checks=NUMERIC_CHECKS,maximum_absolute_difference=MAX_ERROR,prior_unique_hash_checks=len(old),main_holdout_used=False,seconds=time.perf_counter()-start,verifier_sha256=sha('tools/verify_final_variant_prediction.py'))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E032/v1');a=ap.parse_args();out=(ROOT/a.output).resolve();assert out.is_relative_to(ROOT)
 try:
  result=verify(out);p=out/'validation.json'
  if p.exists():print('Existing validation preserved; current check:',result)
  else:dump(p,result);print(result)
 except Exception:
  p=ROOT/'logs'/('E032_verification_failure_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.json');dump(p,dict(traceback=traceback.format_exc()));raise
if __name__=='__main__':main()
