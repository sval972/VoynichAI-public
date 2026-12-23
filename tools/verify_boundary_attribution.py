from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
import sys,math,json,re
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
out=root/'results/E105/v1';assert not (out/'validation.json').exists();reg=load('data/metadata/E105_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in {**reg['input_hashes'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==h
canon=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':'))
def close(a,b):assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-9),(a,b)
def statcheck(saved,values,denom):
 assert saved['n']==len(values)
 total=math.fsum(values);positive=math.fsum(x for x in values if x>0);negative=math.fsum(x for x in values if x<0)
 for k,v in dict(gain_sum=total,positive_sum=positive,negative_sum=negative,mean=total/len(values) if values else None,contribution=total/denom if denom else None).items():close(saved[k],v)
 close(total,positive+negative)
rows_checked=cells_checked=tops_checked=0;maps=load('results/E008/v1/mapping_inventory.json');root_summary=load(out/'summary.json');alltops=[];alllabels={};focus={}
for name,folder in zip(reg['source_names'],reg['source_folders']):
 saved=readgz(out/name/'occurrences.jsonl.gz');original=[p for p in readgz(folder+'/predictions.jsonl.gz') if p['budget']==512];assert len(original)==80;assert len(saved)==15360;expected=[]
 for p in original:
  for e,q in zip(p['examples'],p['predictions']):
   expected.append(dict(source=name,fold=p['fold'],repetition=p['repetition'],window_index=e['window_index'],position=e['position'],x=e['x'],y=e['y'],c=e['c'],known_target=q['known_target'],probability_CTX=q['probabilities']['CTX'],probability_EDGE=q['probabilities']['EDGE'],gain=math.log2(q['probabilities']['EDGE']/q['probabilities']['CTX'])))
 for a,b in zip(saved,expected):
  assert set(a)==set(b)
  for k in a:
   if k=='gain':close(a[k],b[k])
   else:assert a[k]==b[k]
 rows_checked+=len(saved);cells=load(out/name/'cells.json');ss=load(out/name/'summary.json');tt=load(out/name/'tops.json');assert ss==root_summary[name];expected_keys=set()
 for partition in ['ALL','KNOWN']:
  rr=[r for r in expected if partition=='ALL' or r['known_target']];statcheck(ss[partition],[r['gain'] for r in rr],len(rr));buckets=defaultdict(list)
  for row in rr:
   ds={'ending':row['x'],'beginning':row['y'],'pair':[row['x'],row['y']],'context':row['c'],'fold':row['fold']}
   if name in ['IT_EVA','ZL_EVA']:ds|={'q_target':row['y']=='q','y_ending':row['x']=='y','y_q_joint':[row['x']=='y',row['y']=='q']}
   for d,k in ds.items():buckets[d,canon(k)].append(row['gain'])
  for (d,k),values in buckets.items():
   match=[c for c in cells if c['partition']==partition and c['dimension']==d and canon(c['key'])==k];assert len(match)==1;statcheck(match[0],values,len(rr));expected_keys.add((partition,d,k));cells_checked+=1
  for d in {d for d,k in buckets}:
   cc=[c for c in cells if c['partition']==partition and c['dimension']==d];assert sum(c['n'] for c in cc)==len(rr);close(math.fsum(c['gain_sum'] for c in cc),ss[partition]['gain_sum']);close(math.fsum(c['contribution'] for c in cc),ss[partition]['mean']);match=[t for t in tt if t['partition']==partition and t['dimension']==d];assert len(match)==1 and match[0]['cells']==sorted(cc,key=lambda c:(-abs(c['gain_sum']),canon(c['key'])))[:5];tops_checked+=1
 assert len(cells)==len(expected_keys);assert len(tt)==len({(p,d) for p,d,k in expected_keys});alltops.append(dict(source=name,tops=tt));units=sorted({r['x'] for r in expected}|{r['y'] for r in expected});mp={r['code']:r['spelling'] for r in maps[name.split('_')[0]]['scoped_rules']} if name.endswith('STA') else None;alllabels[name]=[dict(unit=u,spelling=u if mp is None else mp[u]) for u in units]
 sc=[s['score'] for s in readgz(folder+'/scores.jsonl.gz') if s['budget']==512];close(ss['ALL']['mean'],math.fsum(s['gain']['CTX_minus_EDGE'] for s in sc)/80);nk=sum(s['known_boundaries'] for s in sc);assert nk==ss['KNOWN']['n'];close(ss['KNOWN']['mean'],math.fsum(s['known_bits']['CTX']-s['known_bits']['EDGE'] for s in sc)/nk)
 focus[name]=[c for c in cells if c['partition']=='ALL' and c['dimension'] in ['q_target','y_ending','y_q_joint']]
 print(name,'verified',flush=True)
assert alltops==load(out/'tops.json') and alllabels==load(out/'unit_labels.json');prior=prior_checks();nt=int(re.search(r'Ran (\d+) tests',(out/'tests.txt').read_text()).group(1));dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),occurrences=rows_checked,cells=cells_checked,top_tables=tops_checked,prior_unique_hash_checks=len(prior),tests=nt,main_holdout_used=False));dump(out/'focus_summary.json',focus);print(load(out/'validation.json'))
