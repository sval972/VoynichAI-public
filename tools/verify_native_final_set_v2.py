"""Independent E084 reconstruction and combination/clique verification."""
import sys,itertools,subprocess
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from tools.independent_final_certificate import maximum_compatible
from src.corpus.atomic_units import UnitMap
OUT=ROOT/'results/E084/v2'
def main():
 assert not (OUT/'validation.json').exists();reg=load('data/metadata/E084_preregistration.json');repair=load('data/metadata/E084_repair_v2.json');st=load(OUT/'started.json');assert reg['frozen_utc']<repair['frozen_utc']<st['created_utc']
 for p,h in {**reg['input_hashes'],**repair['hashes'],reg['protocol']:reg['sha256'],'tools/run_native_final_set_v2.py':st['runner_sha256'],'src/statistics/native_final_set_v2.py':st['module_sha256']}.items():assert sha(p)==h,p
 prior=prior_checks();records=readgz('results/E030/v1/records.jsonl.gz');index={(r['view'],r['locus_id']):r for r in records};split=load('data/metadata/folio_split.json');members=load('results/E030/v1/memberships.json');summ=[];combinations=checks=0
 maps={s:UnitMap.read(ROOT/'data/raw/E008_sources'/p) for s,p in [('ZL','STA-Eva_def.bit'),('IT','STA-EvaT_def.bit')]}
 for r in records:
  assert r['split']=='train' and split[r['folio_group']]['split']=='train' and r['page'] in split[r['folio_group']]['pages'];assert len(r['tokens'])==len(r['units'])==len(r['spans'])
  for t,u,s in zip(r['tokens'],r['units'],r['spans']):assert maps[r['view'].split('|')[0]].decode(u)==t and maps[r['view'].split('|')[0]].encode(t)==(u,s)
 paths=sorted(OUT.glob('configuration_*.json'));assert len(paths)==32
 for path in paths:
  result=load(path);name=result['configuration'];source,policy,cohort,panel=name.split('|');view=source+'|'+policy;rows=[index[view,l] for l in members[source+'|'+policy+'|'+cohort]];tokens=[]
  for r in rows:
   for ti,word in enumerate(r['tokens']):tokens.append(dict(id=view+'|'+r['locus_id']+'|'+str(ti),locus_id=r['locus_id'],page=r['page'],folio_group=r['folio_group'],token_index=ti,literal=word,units=list(word) if panel=='EVA' else r['units'][ti]))
  words=[r['units'] for r in tokens];alphabet=sorted(set(itertools.chain.from_iterable(words)));counts=[Counter(w) for w in words];occurrence=[{j for j,c in enumerate(counts) if u in c} for u in alphabet]
  repeated=[[i,next(j for j,c in enumerate(counts) if c[u]>1)] for i,u in enumerate(alphabet) if any(c[u]>1 for c in counts)];bad={i for i,_ in repeated};eligible=[i for i in range(len(alphabet)) if i not in bad]
  edges=[[i,j,min(occurrence[i]&occurrence[j])] for i,j in itertools.combinations(range(len(alphabet)),2) if occurrence[i]&occurrence[j]];forbidden={(i,j) for i,j,_ in edges};frequency=[sum(c[u] for c in counts) for u in alphabet]
  assert result['graph']==dict(alphabet=alphabet,frequency=frequency,repeated=repeated,edges=edges,eligible=eligible)
  witnesses=sorted({w for _,w in repeated}|{w for _,_,w in edges});assert result['witnesses']==[dict(word_index=i,**tokens[i]) for i in witnesses]
  s=result['solution'];five=[]
  for subset in itertools.combinations(eligible,5):
   combinations+=1
   if not any(p in forbidden for p in itertools.combinations(subset,2)):five.append(list(subset))
  assert five==readgz(OUT/s['five_set_path']);assert len(five)==s['five_set_count']==s['sets_by_size'].get('5',0)
  maximum=maximum_compatible(eligible,forbidden);checks+=maximum['states']
  for k in ['alpha','first_maximum','maximum_count']:assert maximum[k]==s[k],(name,k)
  assert s['sets_by_size']['0']==1 and s['sets_by_size'].get('1',0)==len(eligible) and s['sets_by_size'][str(s['alpha'])]==s['maximum_count']
  n=len(alphabet);a=s['alpha'];r=max(0,n-22);cap=dict(observed_symbols=n,required_observed_finals=r,inventory_fits=n<=27,missing_allowed_feasible=n<=27 and a>=r,observed_five_feasible=n<=27 and a>=5,pure_five_set_feasible=a>=5,vacuous_if_all_finals_absent=n<=22);assert cap==result['capacity']
  denom=dict(loci=len(rows),physical_groups=len({r['folio_group'] for r in rows}),tokens=len(words),literal_types=len({t['literal'] for t in tokens}),unit_occurrences=sum(map(len,words)));assert denom==result['denominators']
  support=[dict(unit=u,occurrences=frequency[i],literal_types=len({tokens[j]['literal'] for j in occurrence[i]}),physical_groups=sorted({tokens[j]['folio_group'] for j in occurrence[i]})) for i,u in enumerate(alphabet)];assert support==result['support']
  summ.append(dict(configuration=name,denominators=denom,capacity=cap,alpha=a,five_sets=len(five),maximum=[alphabet[i] for i in s['first_maximum']]))
  print(name,'verified',flush=True)
 assert summ==load(OUT/'summary.json')['configurations'];assert load('results/E084/v1/configuration_01.json')['graph']==load(paths[0])['graph']
 tests=subprocess.run([sys.executable,'-m','unittest','tests.test_native_final_set','tests.test_native_final_set_v2','tests.test_final_certificate','-v'],cwd=ROOT,capture_output=True,text=True);(OUT/'tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');assert tests.returncode==0,tests.stderr
 dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),certificate_sha256=sha('tools/independent_final_certificate.py'),prior_unique_hash_checks=len(prior),tests=18,configurations=32,eligible_five_combinations=combinations,independent_clique_states=checks,main_holdout_used=False,scope='Every graph, witness, five-set, maximum, support, denominator and capacity endpoint; intermediate independence-polynomial coefficients only checked on small fixtures.'))
 print(load(OUT/'validation.json'),flush=True)
if __name__=='__main__':main()
