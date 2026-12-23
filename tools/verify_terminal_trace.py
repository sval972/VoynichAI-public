"""Independent E041 source, event linkage, replay and aggregate reconstruction."""
import sys,hashlib,json,gzip,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,prior_checks
out=ROOT/'results/E041/v1';m=load(out/'manifest.json');a=load(out/'analysis.json');reg=load('data/metadata/E041_preregistration.json');prior=prior_checks()
assert m['status']=='run_complete';assert sha(reg['protocol'])==reg['sha256']==m['protocol_sha256'];assert reg['frozen_utc']<m['created_utc']<a['created_utc'];assert sha(reg['prior_seal'])==reg['prior_seal_sha256'];assert sha('tools/run_terminal_trace.py')==m['runner_sha256'];assert sha('tools/analyze_terminal_trace.py')==a['analyzer_sha256']
for p,h in m['artifacts'].items():assert sha(p)==h,p
for p,h in load('results/E026/v1/manifest.json')['toolchain'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
changed=[];inserted=[]
for f in m['sources']:
 assert sha(f['original'])==f['original_sha256'] and sha(f['adapted'])==f['adapted_sha256'];old=(ROOT/f['original']).read_bytes();new=(ROOT/f['adapted']).read_bytes()
 if old!=new:
  changed.append(Path(f['original']).name);kept=[]
  for line in new.splitlines(keepends=True):
   if line.rstrip(b'\r\n').endswith(b' // E041 observation'):inserted.append(line)
   else:kept.append(line)
  assert b''.join(kept)==old
assert changed==['SelfCitationTextGenerator.java'] and len(inserted)==11 and len(m['sources'])==30
assert all(b'.rand(' not in x and b'.set(' not in x and b'.add(' not in x for x in inserted)
assert len(m['processes'])==5 and all(p['exit_code']==0 and p['seconds']<60 for p in m['processes'])
assert [x['name'] for x in m['runs']]==['traced19','traced55','replay19','disabled19']
for run in m['runs']:
 d=out/run['name'];ref=ROOT/f"results/E026/v1/primary_{run['seed']}";assert sha(d/'generate/generated_text.txt')==sha(ref/'generate/generated_text.txt')==run['raw_sha256'];assert sha(d/'generated_only.txt')==sha(ref/'generated_only.txt')==run['generated_only_sha256'];assert (d/'conf.properties').read_bytes()==(ref/'conf.properties').read_bytes();assert (d/'trace.tsv').exists()==run['trace_enabled']
 if run['trace_enabled']:assert sha(d/'trace.tsv')==run['trace_sha256'] and (d/'trace.tsv').stat().st_size==run['trace_bytes']<=50000000;assert len((d/'trace.tsv').read_text().splitlines())==run['trace_records']<=200000
assert (out/'traced19/trace.tsv').read_bytes()==(out/'replay19/trace.tsv').read_bytes()
mapping=dict(load('results/E039/v1/results.json')['terminal_map']);candidate_total=0;line_total=0;events_total=0
for s in a['seeds']:
 seed=s['seed'];events=[x.split('\t') for x in (out/f'traced{seed}/trace.tsv').read_text().splitlines()];events_total+=len(events);byid=defaultdict(list);start={};end={};order=[]
 for e in events:
  if e[0]=='L':assert int(e[1]) not in start;start[int(e[1])]=e
  elif e[0]=='E':assert int(e[1]) not in end;end[int(e[1])]=e
  else:
   cid=int(e[2]);byid[cid].append(e)
   if e[0]=='C':order.append(cid)
 assert order==list(range(1,len(order)+1));assert sorted(start)==sorted(end)==list(range(1,1200))
 with gzip.open(out/f'candidates_{seed}.jsonl.gz','rt',encoding='utf-8') as f:stored=[json.loads(x) for x in f]
 assert len(stored)==len(byid);candidate_total+=len(stored);accepted=defaultdict(list);reconstructed=[]
 for cid in order:
  rows=byid[cid];C=rows[0];assert C[0]=='C';assert all(e[1]==C[1] for e in rows);lid=int(C[1]);pre=C[6];available=int(C[7]);trim=available<=len(pre);tags=[e[0] for e in rows];assert tags==(['C','T','U','D',tags[-1]] if trim else ['C','D',tags[-1]]) and tags[-1] in ['A','X'];D=rows[-2];z=rows[-1];post=D[3];ok=z[0]=='A';assert ok==(available>=len(post));changed_lookup=False;survived=False
  d=dict(line=lid,candidate=cid,iteration=int(C[3]),proposal_index=int(C[4]),proposal_size=int(C[5]),before=pre,available=available,before_line_length=int(C[8]),before_words=int(C[9]),trimmed=trim,exact_fit_trigger=available==len(pre),after=post,accepted=ok)
  if trim:
   T,U=rows[1:3];before=T[5].split(',');after=U[3].split(',');assert ''.join(before)==pre and before[-1]==T[3];assert mapping.get(T[3],T[3])==T[4];assert ''.join(after)==post and len(post)==int(U[4]);d.update(lookup_in=T[3],lookup_out=T[4],tokens_before=before,tokens_after=after,trim_length=int(U[4]),trim_changed=U[5]=='true');changed_lookup=T[3]!=T[4];survived=after[-1]==T[4] and post.endswith(T[4])
  else:assert post==pre
  d.update(lookup_changed=changed_lookup,lookup_survived=survived,direct_m=bool(ok and changed_lookup and survived and T[4].endswith('m')))
  if ok:
   assert z[4]==post;d['word_index']=int(z[3]);accepted[lid].append((cid,z));assert int(z[5])+int(z[6])==int(start[lid][2])
  else:assert z[3]==post and int(z[4])==available
  d['line_words']=int(end[lid][2]);d['position']=('last' if d['word_index']==d['line_words'] else 'nonlast') if ok else 'rejected';reconstructed.append(d)
 assert reconstructed==stored
 ref=(ROOT/f'results/E026/v1/primary_{seed}/generated_only.txt').read_text().splitlines();line_rows=load(out/f'lines_{seed}.json');assert len(ref)==len(line_rows)==1199;line_total+=len(ref)
 for lid,l in enumerate(line_rows,1):
  wordrows=accepted[lid];assert [int(z[3]) for _,z in wordrows]==list(range(1,len(wordrows)+1));text=' '.join(z[4] for _,z in wordrows);assert text==end[lid][5]==ref[lid-1]==l['text'];assert len(text)==int(end[lid][3]);assert len(wordrows)==int(end[lid][2]);budget=int(start[lid][2]);assert budget==int(end[lid][4]);assert l==dict(line=lid,budget=budget,paragraph_initial=start[lid][3]=='true',paragraph_final=start[lid][4]=='true',word_count=len(wordrows),text=text,overshoot=len(text)-budget)
 totals=dict(candidates=len(stored),trims=sum(x['trimmed'] for x in stored),changed_lookups=sum(x['lookup_changed'] for x in stored),accepted=sum(x['accepted'] for x in stored),rejected=sum(not x['accepted'] for x in stored),exact_fit_trims=sum(x['exact_fit_trigger'] for x in stored),overshoot_lines=sum(x['overshoot']>0 for x in line_rows),overshoot_histogram={str(k):v for k,v in Counter(x['overshoot'] for x in line_rows).items()});assert totals==s['totals']
 groups=defaultdict(list)
 for x in stored:
  if x['trimmed']:groups[(x['lookup_in'],x['lookup_out'])].append(x)
 assert [(p['input'],p['output']) for p in s['lookup_pairs']]==sorted(groups)
 for pair in s['lookup_pairs']:
  g=groups[pair['input'],pair['output']];expected=dict(input=pair['input'],output=pair['output'],attempts=len(g),survived=sum(x['lookup_survived'] for x in g),accepted=sum(x['accepted'] for x in g),rejected=sum(not x['accepted'] for x in g),last=sum(x['position']=='last' for x in g),nonlast=sum(x['position']=='nonlast' for x in g),direct_m_last=sum(x['direct_m'] and x['position']=='last' for x in g),direct_m_nonlast=sum(x['direct_m'] and x['position']=='nonlast' for x in g));assert expected==pair
 for p in s['panels']:
  selected=[x for x in stored if x['accepted'] and x['line_words']>=p['min_line_words']];assert len(selected)==p['emitted_words']
  for position,v in p['positions'].items():
   group=[x for x in selected if x['position']==position and x['after'].endswith('m')];categories=Counter()
   for x in group:categories['direct_surviving_m_lookup' if x['direct_m'] else 'm_lookup_not_surviving' if x['lookup_changed'] and x['lookup_out'].endswith('m') else 'no_direct_m_lookup']+=1
   direct=categories.get('direct_surviving_m_lookup',0);assert v==dict(m_words=len(group),categories=dict(categories),direct_fraction=str(Fraction(direct,len(group))) if group else None)
  last=p['positions']['last'];assert p['majority_prediction']==('unassessable' if not last['m_words'] else 'passed' if Fraction(last['direct_fraction'])>Fraction(1,2) else 'failed')
 # Cross-study accounting, no new native calculation.
 old=next(t for t in load('results/E040/v1/results.json')['summaries'] if t['seed']==seed)
 for p,code in zip(s['panels'],['A','C']):
  previous=next(t for t in old['panels'] if t['panel']==code)
  for position in ['last','nonlast']:assert p['positions'][position]['m_words']==previous['positions'][position]['endings']['m']
p=subprocess.run([sys.executable,'tools/test_terminal_trace.py'],cwd=ROOT,capture_output=True,text=True);log=p.stdout+p.stderr;assert p.returncode==0,log;(out/'scientific_tests.log').write_text(log,encoding='utf-8')
v=dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),prior_unique_hash_checks=len(prior),candidate_rows=candidate_total,generated_lines=line_total,trace_events=events_total,reversible_insertions=11,raw_output_replays=4,scientific_tests=7,verifier_sha256=sha('tools/verify_terminal_trace.py'));assert not (out/'validation.json').exists();dump(out/'validation.json',v);print(v)
