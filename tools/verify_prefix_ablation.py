"""E068 independent intervention/trace/surface checks; frozen metric audit combined."""
import sys,hashlib,io,unittest
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from decimal import Decimal as D,getcontext
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
getcontext().prec=50;out=ROOT/'results/E068/v1';assert not (out/'validation.json').exists();reg=load('data/metadata/E068_preregistration.json');m=load(out/'manifest.json');a=load(out/'lineage.json');prior=prior_checks();assert m['status']=='run_complete' and m['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**m['prepared_files'],**m['artifacts'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_prefix_ablation.py':m['runner_sha256'],'tools/analyze_prefix_ablation.py':a['analyzer_sha256'],'src/statistics/prefix_ablation.py':a['parser_sha256']}.items():assert sha(p)==h,p
changed=[];guard_count=0;insertions=0
for source in m['sources']:
 old=(ROOT/source['original']).read_bytes();new=(ROOT/source['adapted']).read_bytes();assert sha(source['original'])==source['original_sha256'] and sha(source['adapted'])==source['adapted_sha256'];kept=[line for line in new.splitlines(True) if not line.rstrip(b'\n').endswith(b' // E068 observation')];stripped=b''.join(kept);guard_count+=stripped.count(b'!E068Trace.NO_SPECIAL && ');stripped=stripped.replace(b'!E068Trace.NO_SPECIAL && ',b'');assert stripped==old;insertions+=len(new.splitlines())-len(kept)
 if old!=new:changed.append(Path(source['original']).name)
assert guard_count==1 and sorted(changed)==['SelfCitationTextGenerator.java','SlimGroupMorpher.java'] and insertions==17
for p,h in load('results/E026/v1/manifest.json')['toolchain'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
assert all(p['exit_code']==0 for p in m['processes']) and len(m['runs'])==5
for r in m['runs']:
 folder=out/r['name'];assert sha(folder/'generate/generated_text.txt')==r['raw_sha256'] and sha(folder/'generated_only.txt')==r['generated_only_sha256'] and sha(folder/'trace.tsv')==r['trace_sha256']
 if not r['no_special']:assert r['raw_sha256']==sha(f"results/E026/v1/primary_{r['seed']}/generate/generated_text.txt") and r['trace_sha256']==sha(f"results/E067/v2/traced{r['seed']}/trace.tsv")
assert m['runs'][2]['raw_sha256']==m['runs'][4]['raw_sha256'] and m['runs'][2]['trace_sha256']==m['runs'][4]['trace_sha256']
events_checked=prefix_checked=boundaries=emissions=0;traces={}
for result in a['runs']:
 variant=result['variant'];seed=result['seed'];name=f'{variant}_{seed}';text=(out/name/'trace.tsv').read_text(encoding='utf-8');traces[(variant,seed)]=text.splitlines();rows=[r.split('\t') for r in text.splitlines()];events_checked+=len(rows);byline=defaultdict(list);bycall=defaultdict(list);proposals=[];draws=[]
 for r in rows:
  byline[int(r[1])].append(r)
  if int(r[3]):bycall[int(r[3])].append(r)
  if r[0]=='P':proposals.append(r)
  if r[0]=='C':draws.append(r)
 bins=[0]*600
 for r in draws:j,state,draw=map(int,r[4:]);bins[(300 if j==0 else 0)+100*state+draw]+=1
 triggers=[];actual=[]
 for cid,events in bycall.items():
  previous=[];lastdraw=None
  for r in events:
   if r[0]=='C':lastdraw=tuple(map(int,r[4:]))
   elif r[0]=='P':
    pid,j=int(r[4]),int(r[5]);prefix,source,first=r[6:9];state,draw=int(r[9]),int(r[10]);assert lastdraw==(j,state,draw) and j==len(previous);trigger=j==0 and state==2 and draw<90;taken=trigger and variant=='BASE';assert (r[11]=='true')==taken
    if taken:expected='q'
    else:
     expected=None
     for limit,candidate in [(5,'l'),(34,'o'),(40,'y'),(61,'ch'),(72,'sh'),(88,'q')]:
      if draw<limit and candidate not in previous:expected=candidate;break
     if expected is None:expected='d' if draw<99 else 'x' if j==0 else 'o'
    assert prefix==expected;previous.append(prefix);prefix_checked+=1
    if trigger:triggers.append(r)
    if taken:actual.append(r)
 lines=[]
 for lid,events in sorted(byline.items()):
  assert events[0][0]=='L' and events[-1][0]=='E';f=events[0];budget=int(f[4]);words=[];line='';initial=True
  for r in events:
   if r[0]=='A':
    slot=int(r[4]);word=r[5];assert int(r[6])==len(words);sep='' if slot==0 and initial else ' '
    if slot==0 and initial:initial=False
    words.append(word);line+=sep+word;assert int(r[7])==budget-len(line)
  assert events[-1][4:]==[str(len(words)),line];lines.append(dict(line=lid,budget=budget,paragraph_initial=f[5]=='true',paragraph_final=f[6]=='true',words=words,text=line));emissions+=len(words)
 assert lines==readgz(out/f'lines_{name}.jsonl.gz');generated=(out/name/'generated_only.txt').read_text(encoding='utf-8');assert '\n'.join(r['text'] for r in lines)+'\n'==generated
 cells=[[0,0],[0,0]]
 for line in generated.splitlines():
  words=line.split()
  for previous,nextword in zip(words,words[1:]):cells[int(previous[-2:]=='dy')][int(nextword[:1]=='q')]+=1
 n=sum(map(sum,cells));rates=[Fraction(row[1],sum(row)) if sum(row) else None for row in cells];difference=rates[1]-rates[0] if None not in rates else None;rat=lambda x:[x.numerator,x.denominator] if x is not None else None;surface=dict(cells=cells,boundaries=n,p_q_given_not_dy=rat(rates[0]),p_q_given_dy=rat(rates[1]),risk_difference=rat(difference));assert all(result['surface'][k]==v for k,v in surface.items());mi=D(0)
 for i in range(2):
  for j in range(2):
   count=cells[i][j]
   if count:mi+=D(count)/D(n)*(D(count*n)/D(sum(cells[i])*sum(row[j] for row in cells))).ln()/D(2).ln()
 assert abs(float(mi)-result['surface']['mi_bits'])<1e-12;boundaries+=n
 summary=result['lineage'];assert summary['source_iterations']==sum(r[0]=='S' for r in rows) and summary['morphology_calls']==sum(r[0]=='B' for r in rows) and summary['ordinary_proposals']==len(proposals)-len(actual);assert summary['bins']==bins and summary['prefix_proposals']==len(proposals)==len(draws) and summary['special_proposals']==len(actual) and summary['trigger_opportunities']==len(triggers) and summary['trigger_prefixes']==dict(sorted(Counter(r[6] for r in triggers).items())) and summary['total_emitted_words']==sum(len(r['words']) for r in lines) and summary['lines']==1199
 if variant=='BASE':
  original=next(r for r in load('results/E067/v2/analysis.json')['seeds'] if r['seed']==seed);assert {k:v for k,v in summary.items() if k not in ('trigger_opportunities','trigger_prefixes')}=={k:v for k,v in original.items() if k!='seed'};assert readgz(out/f'special_{name}.jsonl.gz')==readgz(f'results/E067/v2/special_proposals_{seed}.jsonl.gz')
 else:assert not actual and not readgz(out/f'special_{name}.jsonl.gz') and all(value==0 for value in summary['statuses'].values())
for result in a['divergences']:
 seed=result['seed'];left=traces[('BASE',seed)];right=traces[('NO_SPECIAL',seed)];n=next(i for i in range(min(len(left),len(right))) if left[i]!=right[i]);assert result['first_different_trace_record']==n+1 and result['base_event']==left[n] and result['no_special_event']==right[n] and left[n].startswith('P\t') and right[n].startswith('P\t');ll=(out/f'BASE_{seed}/generated_only.txt').read_text().splitlines();rr=(out/f'NO_SPECIAL_{seed}/generated_only.txt').read_text().splitlines();j=next(i for i,(x,y) in enumerate(zip(ll,rr)) if x!=y);assert result['first_different_generated_line']==j+1 and result['base_line']==ll[j] and result['no_special_line']==rr[j]
metric=load(out/'metrics/validation.json');assert metric['status']=='pass' and metric['verifier_sha256']==sha('tools/verify_prefix_ablation_metrics.py') and metric['results_sha256']==sha(out/'metrics/results.json')
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(x) for x in ('tests.test_prefix_lineage','tests.test_prefix_ablation')]);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert test.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_prefix_ablation.py'),tests=test.testsRun,metric_tests=metric['tests'],prior_unique_hash_checks=len(prior),source_files=len(m['sources']),guard_changes=guard_count,marked_insertions=insertions,events=events_checked,prefix_choices=prefix_checked,boundaries=boundaries,emitted_words=emissions,metric_sample_analyses=metric['sample_analyses'],metric_reference_tables=metric['reference_tables'],main_holdout_used=False));print(load(out/'validation.json'))
