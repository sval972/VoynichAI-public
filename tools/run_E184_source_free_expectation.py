from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import sys,json,gzip,math,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E184_expectation_helpers import additional_cases,extra_allocations
from src.statistics.allocation_expectation import expected_allocation_score
from src.statistics.page_allocation_controls import CountAllocationScorer
O=Path('results/E184/v1');r=load('data/metadata/E184_preregistration.json');assert not (O/'summary.json').exists()
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert sha(r['protocol'])==r['sha256'];started=time.perf_counter();cases=load('results/E181/v1/cases.json')+additional_cases();dump(O/'cases.json',cases);means=defaultdict(list)
with gzip.open('results/E181/v1/allocation_ledger.jsonl.gz','rt',encoding='utf-8') as f:
 for line in f:z=json.loads(line);means[z['case'],z['scope']].append(z['score'])
extra=0
with (O/'extra_allocation_ledger.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as f:
 for c in cases[5:]:
  scorer=CountAllocationScorer(c['slots'])
  for scope in ('physical_group','development_fold'):
   for n,index in enumerate(extra_allocations(c,scope)):
    score=scorer.score(index,scope);means[c['name'],scope].append(score);f.write((json.dumps(dict(case=c['name'],scope=scope,allocation=n,donor_indices=index,score=score),separators=(',',':'))+'\n').encode());extra+=1
   f.flush();raw.flush()
assert extra==450;results=[];maximum=0.
for c in cases:
 for scope in ('physical_group','development_fold'):
  values=means[c['name'],scope];analytic=expected_allocation_score(c['slots'],scope);ref={k:{j:math.fsum(z[k][j] for z in values)/len(values) for j in values[0][k]} for k in ('page_nll_bits','folio_bits_per_character')};ref.update({k:math.fsum(z[k] for z in values)/len(values) for k in ('folio_weighted_bits','character_weighted_bits')});ref['total_nll_bits']=math.fsum(ref['page_nll_bits'].values());differences=[abs(analytic[k][j]-ref[k][j]) for k in ('page_nll_bits','folio_bits_per_character') for j in ref[k]]+[abs(analytic[k]-ref[k]) for k in ('folio_weighted_bits','character_weighted_bits','total_nll_bits')];d=max(differences);maximum=max(maximum,d);results.append(dict(case=c['name'],scope=scope,allocations=len(values),analytic=analytic,exhaustive_mean=ref,maximum_difference=d,prediction_pass=d<=1e-10));dump(O/'progress.json',dict(completed_comparisons=len(results),seconds=time.perf_counter()-started));print(dict(case=c['name'],scope=scope,maximum_difference=d,seconds=time.perf_counter()-started),flush=True)
dump(O/'case_results.json',results);dump(O/'summary.json',dict(comparisons=18,original_allocations=5062,extra_allocations=450,total_allocations=5512,maximum_mean_difference=maximum,all_predictions_pass=all(z['prediction_pass'] for z in results),manuscript_content_parsed=False,mean_only_not_variance_or_tail=True));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(load(O/'summary.json'))
