"""E128 independent source, probability and frozen-summary replay; no import-time I/O."""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import sys,re,json,math,random,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_prospective_models import counts,rational
from src.corpus.atomic_units import UnitMap
MODELS=['CTX','QY','EDGE'];PAIRS=[('CTX','QY'),('CTX','EDGE'),('QY','EDGE')]
def sums(rows):
 out={}
 for part in ['ALL','KNOWN']:
  rr=[r for r in rows if part=='ALL' or r['known_target']];n=len(rr)
  out[part]=dict(n=n,loss={k:math.fsum(r['bits'][k] for r in rr)/n if n else None for k in MODELS},gains={a+'_minus_'+b:math.fsum(r['bits'][a]-r['bits'][b] for r in rr)/n if n else None for a,b in PAIRS})
 return out
def close(a,b):
 if isinstance(a,dict):assert set(a)==set(b);[close(a[k],b[k]) for k in a]
 elif isinstance(a,list):assert len(a)==len(b);[close(x,y) for x,y in zip(a,b)]
 elif isinstance(a,float):assert isinstance(b,(int,float)) and abs(a-b)<1e-11,(a,b)
 else:assert a==b,(a,b)
def percentile(values,q):
 values=sorted(values);position=(len(values)-1)*q;left=int(position);right=math.ceil(position);return values[left]+(values[right]-values[left])*(position-left)
def verify():
 R=Path('results/E128/v1');reg=load('data/metadata/E128_preregistration.json');lock=load(reg['lock']);assert sha(reg['lock'])==reg['lock_sha256'];assert sha(reg['scientific_protocol'])==reg['scientific_protocol_sha256']
 for p,h in {**lock['input_hashes'],**lock['code_hashes'],**lock['verification_reference_hashes']}.items():assert sha(p)==h
 started=load(R/'started.json');assert lock['created_utc']<reg['frozen_utc']<started['created_utc'];summary=load(R/'summary.json');roles=load('data/metadata/folio_split.json');allowed=set(lock['allowed_validation_pages']);reference=defaultdict(list)
 # Read JSON metadata headers before deserializing only permitted page/source records.
 for line in Path('data/processed/loci.jsonl').open(encoding='utf-8'):
  source=re.search(r'"source_id":\s*"([^"]+)"',line);page=re.search(r'"page":\s*"([^"]+)"',line)
  if source and page and source[1] in ['IT','ZL'] and page[1] in allowed:reference[source[1]].append(json.loads(line))
 distributions=probabilities=predictions_count=windows_count=eligible_count=0
 for source in ['IT','ZL']:
  rows=readgz(f'results/E128/v1/{source}/selected_loci.jsonl.gz');assert rows==reference[source];assert all(r['split']=='validation' and r['folio_group'] in lock['allowed_validation_groups'] and roles[r['folio_group']]['split']=='validation' for r in rows);rawpath='data/raw/transcriptions/'+('IT2a-n.txt' if source=='IT' else 'ZL3b-n.txt');rawlines=Path(rawpath).read_text(encoding='utf-8-sig').splitlines()
  for r in rows:assert '\n'.join(rawlines[r['source_line_start']-1:r['source_line_end']])==r['raw_source_lines']
  mapper=UnitMap.read('data/raw/E008_sources/'+('STA-EvaT_def.bit' if source=='IT' else 'STA-Eva_def.bit'))
  expected_elig=[dict(source=r['source_id'],locus_id=r['locus_id'],page=r['page'],group_id=r['folio_group'],eligible=r['line_analysis_eligible'],exclusions=r['line_analysis_exclusions'],tokens=r['strict_tokens'],effective_variables=r['effective_variables'],page_variables=r['page_variables']) for r in rows]
  eligible=sorted((r for r in rows if r['line_analysis_eligible']),key=lambda r:r['locus_id']);eligible_count+=len(eligible)
  for unit in ['EVA','STA']:
   config=source+'_'+unit;d=R/config;assert readgz(d.as_posix()+'/eligibility.jsonl.gz')==expected_elig;pool=readgz(d.as_posix()+'/pool.jsonl.gz');expected=[]
   for r in eligible:
    tokens=r['strict_tokens']
    for start in range(0,len(tokens)-3,4):
     content=tokens[start:start+4];units=[list(t) if unit=='EVA' else mapper.encode(t)[0] for t in content];expected.append(dict(segment_id=r['locus_id'],group_id=r['folio_group'],start=start,content=content,units=units,page=r['page'],variables=r['effective_variables']))
   assert pool==expected;windows_count+=len(pool);ss=load(d/'summary.json');close(ss,summary[config]);ready=len(pool)>=reg['readiness']['windows'] and len({w['group_id'] for w in pool})>=reg['readiness']['physical_groups'];assert ss['readiness']==ready
   if not ready:assert not ss['prediction_supported'];continue
   meta=lock['models'][config];assert sha(meta['model'])==meta['model_sha256'] and sha(meta['training'])==meta['training_sha256'];s=counts(readgz(meta['training']),load(meta['model']));pred=readgz(d.as_posix()+'/predictions.jsonl.gz');assert len(pred)==3*len(pool);expected_examples=[]
   for wi,w in enumerate(pool):
    for j in range(3):
     a,b=w['units'][j:j+2];expected_examples.append(dict(window_index=wi,position=j,x=a[-1],y=b[0],c=[min(3,len(a)),min(3,len(b)),j]))
   seen=set();endings={x for x,c in s['xy']}
   for r,e in zip(pred,expected_examples):
    for k,v in e.items():assert r[k]==v
    w=pool[e['window_index']]
    for k,v in dict(group_id=w['group_id'],page=w['page'],locus_id=w['segment_id'],window_start=w['start'],variables=w['variables']).items():assert r[k]==v
    t=s['ids'].get(r['y'],0);assert r['target_id']==t and r['known_target']==(t!=0) and r['b']==(r['x']==s['y_unit']) and r['q']==(r['y']==s['q_unit']);exact=rational(s,t,r['c'],r['x'])
    for k,p in exact.items():assert abs(float(p)-r['probabilities'][k])<1e-12 and abs(-math.log2(float(p))-r['bits'][k])<1e-11;probabilities+=1
    flags=dict(unseen_control=tuple(r['c']) not in s['cy'],unseen_edge_context=(r['x'],tuple(r['c'])) not in s['xy'],unseen_ending=r['x'] not in endings,unseen_binary_context=(r['b'],tuple(r['c'])) not in s['binary'])
    assert all(r[k]==v for k,v in flags.items());key=r['x'],tuple(r['c'])
    if key not in seen:
     distribution=[rational(s,t,r['c'],r['x']) for t in range(s['A'])]
     for k in MODELS:assert sum(p[k] for p in distribution)==1
     seen.add(key);distributions+=1
   predictions_count+=len(pred);close(ss['scores'],sums(pred));assert ss['prediction_supported']==(ss['scores']['ALL']['gains']['CTX_minus_QY']>0);assert ss['unknown_targets']==sum(not r['known_target'] for r in pred)
   for k,n in ss['unseen_support'].items():assert n==sum(r[k] for r in pred)
   groups=defaultdict(list)
   for r in pred:groups[r['group_id']].append(r)
   expected_groups={g:sums(rr) for g,rr in sorted(groups.items())};close(ss['folios']['groups'],expected_groups);gains=[x['ALL']['gains']['CTX_minus_QY'] for x in expected_groups.values()];close(ss['folios']['macro'],math.fsum(gains)/len(gains));assert ss['folios']['positive_groups']==sum(v>0 for v in gains)
   seed=int.from_bytes(hashlib.sha256(('E128-v1|'+config+'|folio-bootstrap').encode()).digest()[:16],'big');rng=random.Random(seed);stats=[(v['ALL']['n'],v['ALL']['n']*v['ALL']['gains']['CTX_minus_QY'],v['ALL']['gains']['CTX_minus_QY']) for v in expected_groups.values()];pooled=[];macro=[]
   for _ in range(reg['bootstrap_replicates']):
    selected=[stats[rng.randrange(len(stats))] for i in stats];pooled.append(math.fsum(t[1] for t in selected)/sum(t[0] for t in selected));macro.append(math.fsum(t[2] for t in selected)/len(selected))
   bs=ss['folios']['bootstrap'];assert bs['seed']==seed and bs['replicates']==reg['bootstrap_replicates'];close(bs['pooled_percentiles'],[percentile(pooled,q) for q in [.025,.975]]);close(bs['macro_percentiles'],[percentile(macro,q) for q in [.025,.975]])
   for category in ['Currier','I','contexts']:
    groups=defaultdict(list)
    for r in pred:
     value=','.join(map(str,r['c'])) if category=='contexts' else r['variables'].get('L' if category=='Currier' else 'I','unknown')
     if category=='Currier' and value not in ['A','B']:value='unknown'
     groups[value].append(r)
    close(ss[category],{k:sums(rr) for k,rr in sorted(groups.items())})
   for cell in ss['joint_cells']:
    rr=[r for r in pred if r['b']==cell['b'] and r['q']==cell['q']];assert cell['n']==len(rr)
    close(cell['contributions'],{a+'_minus_'+z:math.fsum(r['bits'][a]-r['bits'][z] for r in rr)/len(pred) for a,z in PAIRS})
   for key,v in ss['scores']['ALL']['gains'].items():assert abs(sum(c['contributions'][key] for c in ss['joint_cells'])-v)<1e-12
 decision=load(R/'decision.json');assert decision['prediction_pass']==(len(summary)==4 and all(s['readiness'] and s['prediction_supported'] for s in summary.values()));assert not decision['final_test_used'] and not decision['Arabic_reserved_used'] and decision['no_model_change'];exposure=load(R/'exposure.json');assert exposure['allowed_validation_groups']==lock['allowed_validation_groups'] and exposure['source_filter_before_feature_parsing'] and exposure['main_validation_now_exposed'];prior=prior_checks();dump(R/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),selected_eligible_loci=eligible_count,windows_replayed=windows_count,target_predictions_replayed=predictions_count,rational_target_probabilities=probabilities,complete_distributions_replayed=distributions,bootstrap_draws_per_config=2000,prior_unique_hash_checks=len(prior),validation_groups_exposed=18,final_test_used=False,Arabic_reserved_used=False));print(load(R/'validation.json'))
if __name__=='__main__':verify()

