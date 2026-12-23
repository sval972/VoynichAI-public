"""E095 independent word-derived supports, coordinate bounds and Pareto profiles."""
import sys,subprocess
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=ROOT/'results/E095/v1'
def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E095_preregistration.json');started=load(OUT/'started.json');assert started['created_utc']>reg['frozen_utc']
 for p,h in {**reg['inputs'],**started['hashes'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
 raw=readgz('results/E030/v1/records.jsonl.gz');split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');index={(r['view'],r['locus_id']):r for r in raw};summ=[];profile_count=dominance_checks=0
 for r in raw:assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages']
 for ci,old in enumerate(load('results/E094/v1/summary.json')['configurations'],1):
  source,policy,cohort,panel=old['configuration'].split('|');records=[index[source+'|'+policy,l] for l in members[source+'|'+policy+'|'+cohort]];words=[list(w) if panel=='EVA' else r['units'][i] for r in records for i,w in enumerate(r['tokens'])];frequency=Counter(u for w in words for u in w);alphabet=sorted(frequency);assert len(words)==old['denominators']['tokens'];graph=load(f'results/E084/v2/configuration_{ci:02}.json')['graph'];assert alphabet==graph['alphabet'] and [frequency[u] for u in alphabet]==graph['frequency'];subsets=readgz(f'results/E094/v1/subsets_{ci:02}.jsonl.gz');endpoints={}
  for mode in ['MISSING_ALLOWED','OBSERVED_FIVE']:
   feasible=old['mechanisms'][mode]['feasible']
   if not feasible:endpoints[mode]=dict(feasible=False,profiles=[],coordinate_maxima=None,coordinate_attainers=[],joint_envelope_sets=[],nondominated=[]);continue
   allowed=[r['indices'] for r in subsets if (len(r['indices'])>=old['required_observed_finals'] if mode=='MISSING_ALLOWED' else len(r['indices'])==5)];profiles=[];byprofile=defaultdict(list)
   for ids in allowed:
    units=[alphabet[i] for i in ids];counts=sorted([frequency[u] for u in units]+[0]*(5-len(ids)),reverse=True);row=dict(indices=ids,units=units,counts=counts,total=sum(counts));profiles.append(row);byprofile[tuple(counts)].append(ids)
   profile_count+=len(profiles);maxima=[max(v[i] for v in byprofile) for i in range(5)];attainers=[[p['indices'] for p in profiles if p['counts'][i]==maxima[i]] for i in range(5)];frontier=[]
   for p in sorted(byprofile,reverse=True):
    dominated=False
    for q in byprofile:
     dominance_checks+=1
     if all(x<=y for x,y in zip(p,q)) and any(x<y for x,y in zip(p,q)):dominated=True;break
    if not dominated:frontier.append(dict(counts=list(p),sets=byprofile[p]))
   endpoints[mode]=dict(feasible=True,profiles=profiles,coordinate_maxima=maxima,coordinate_attainers=attainers,joint_envelope_sets=[p['indices'] for p in profiles if p['counts']==maxima],nondominated=frontier)
  row=dict(configuration=old['configuration'],denominators=old['denominators'],mechanisms=endpoints);assert row==load(OUT/f'configuration_{ci:02}.json');summ.append(dict(configuration=row['configuration'],words=row['denominators']['tokens'],mechanisms={m:{k:v for k,v in r.items() if k!='profiles'} for m,r in endpoints.items()}))
 controls={}
 for name in ['HE_BIBLE_FIT','HE_INTRODUCTION']:
  rows=readgz(f'results/E094/v1/{name}_audit.jsonl.gz');counts={chr(i):0 for i in [1498,1501,1503,1507,1509]}
  for r in rows:
   for c in r['target']:
    if c in counts:counts[c]+=1
  pairs=sorted(counts.items(),key=lambda item:(-item[1],item[0]));ranked=[dict(rank=i+1,unit=u,count=n,rate=dict(numerator=n,denominator=len(rows))) for i,(u,n) in enumerate(pairs)];ties=[v for v,n in Counter(counts.values()).items() if n>1];controls[name]=dict(words=len(rows),ranked=ranked,tied_counts=sorted(ties,reverse=True))
 assert load(OUT/'summary.json')==dict(configurations=summ,controls=controls,main_holdout_used=False);tests=subprocess.run([sys.executable,'-m','unittest','tests.test_final_profile','tests.test_final_support_bound_v2'],cwd=ROOT,capture_output=True,text=True,timeout=120);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0;prior=len(prior_checks());dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),prior_unique_hashes=prior,tests=15,configurations=len(summ),feasible_profiles=profile_count,dominance_comparisons=dominance_checks,control_words=22041,main_holdout_used=False));print('PASS',profile_count,dominance_checks,prior,flush=True)
if __name__=='__main__':main()
