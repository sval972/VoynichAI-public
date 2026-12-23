"""E067 independent event joins, source reversibility and exact-output checks."""
import sys,io,unittest,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
out=ROOT/'results/E067/v2';assert not (out/'validation.json').exists();reg=load('data/metadata/E067_preregistration.json');m=load(out/'manifest.json');analysis=load(out/'analysis.json');prior=prior_checks();assert m['status']=='run_complete' and m['created_utc']>reg['frozen_utc']
for p,h in {**reg['input_hashes'],**m['prepared_files'],**m['artifacts'],reg['protocol']:reg['sha256'],reg['prior_seal']:reg['prior_seal_sha256'],'tools/run_prefix_lineage_v2.py':m['runner_sha256'],'tools/analyze_prefix_lineage.py':analysis['analyzer_sha256'],'src/statistics/prefix_lineage.py':analysis['parser_sha256']}.items():assert sha(p)==h,p
failure=load('results/E067/v1/preparation_failure.json');assert sha('tools/run_prefix_lineage.py')==failure['runner_sha256']
for p,h in failure['partial_hashes'].items():assert sha(p)==h
amend=load('data/metadata/E067_preparation_amendment_v2.json');assert sha(amend['corrected_runner'])==amend['runner_sha256'] and sha(amend['failed_attempt'])==amend['failed_attempt_sha256']
changed=[];insertions=0
for source in m['sources']:
 old=(ROOT/source['original']).read_bytes();new=(ROOT/source['adapted']).read_bytes();assert sha(source['original'])==source['original_sha256'] and sha(source['adapted'])==source['adapted_sha256'];kept=[line for line in new.splitlines(True) if not line.rstrip(b'\n').endswith(b' // E067 observation')];assert b''.join(kept)==old;insertions+=len(new.splitlines())-len(kept)
 if old!=new:changed.append(Path(source['original']).name)
assert sorted(changed)==['SelfCitationTextGenerator.java','SlimGroupMorpher.java'] and all(p['exit_code']==0 for p in m['processes'])
for p,h in load('results/E026/v1/manifest.json')['toolchain'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
for r in m['runs']:
 base=out/r['name'];assert sha(base/'generate/generated_text.txt')==r['raw_sha256']==sha(f"results/E026/v1/primary_{r['seed']}/generate/generated_text.txt");assert sha(base/'generated_only.txt')==r['generated_only_sha256']==sha(f"results/E026/v1/primary_{r['seed']}/generated_only.txt");assert (base/'trace.tsv').exists()==r['trace_enabled']
assert m['runs'][0]['trace_sha256']==m['runs'][2]['trace_sha256'];oldbins={r['seed']:r for r in load('results/E028/v1/manifest.json')['runs']};event_count=proposal_count=emission_count=0
# Source-supported slot lineage constraints: immutable base implementation.
base=(ROOT/'data/processed/E026/v1/primary/src/de/voynich/text/morph/AbstractBaseGroupMorpher.java').read_text(encoding='utf-8');reuse=base[base.index('    void reuseLastMorphedGroup('):base.index('    abstract GlyphGroup replaceRandomToken',base.index('    void reuseLastMorphedGroup('))];assert 'ret.set(' not in reuse and reuse.count('ret.add(')==2 and 'ret.size() > 1' in reuse and 'tryToAddPrefix(' not in reuse
for seed in (19,55):
 events=[]
 for raw in (out/f'traced{seed}/trace.tsv').read_text(encoding='utf-8').splitlines():
  f=raw.split('\t');events.append((f[0],int(f[1]),int(f[2]),int(f[3]),f[4:]))
 event_count+=len(events);bycall=defaultdict(list);byline=defaultdict(list)
 for event in events:
  kind,lid,it,cid,f=event;byline[lid].append(event)
  if cid:bycall[cid].append(event)
 calls={cid:rows for cid,rows in bycall.items() if any(r[0]=='B' for r in rows)};source_events=[r for r in events if r[0]=='S'];assert [r[2] for r in source_events]==list(range(1,len(source_events)+1));assert len(calls)==sum(r[4][0]=='true' for r in source_events)
 lines=[]
 for lid,rows in sorted(byline.items()):
  first=rows[0];last=rows[-1];assert first[0]=='L' and last[0]=='E';words=[];text='';initial=True;budget=int(first[4][0])
  for kind,_,it,cid,f in rows:
   if kind=='A':
    slot=int(f[0]);assert int(f[2])==len(words);separator='' if slot==0 and initial else ' '
    if slot==0 and initial:initial=False
    words.append(f[1]);text+=separator+f[1];assert int(f[3])==budget-len(text)
  assert last[4]==[str(len(words)),text];lines.append(dict(line=lid,budget=budget,paragraph_initial=first[4][1]=='true',paragraph_final=first[4][2]=='true',words=words,text=text));emission_count+=len(words)
 assert lines==load(out/f'lines_{seed}.json') and '\n'.join(r['text'] for r in lines)+'\n'==(out/f'traced{seed}/generated_only.txt').read_text(encoding='utf-8')
 details=[];bins=[0]*600;allp=[r for r in events if r[0]=='P'];assert [int(r[4][0]) for r in allp]==list(range(1,len(allp)+1))
 for kind,lid,it,cid,f in events:
  if kind=='C':j,state,draw=map(int,f);bins[(300 if j==0 else 0)+100*state+draw]+=1
 for event in allp:
  kind,lid,it,cid,f=event;pid,j=int(f[0]),int(f[1]);special=(j==0 and int(f[5])==2 and int(f[6])<90);assert (f[7]=='true')==special
  if not special:continue
  rows=calls[cid];stages={r[0]:r[4][1].split(',') if r[4][1] else [] for r in rows if r[0] in ('R','H','F')};success=[r for r in rows if r[0]=='Y' and int(r[4][0])==pid];assert len(success)<=1;eligible=f[4] in ('o','y');assert bool(success)==eligible and f[2]=='q';r=dict(proposal=pid,call=cid,line=lid,iteration=it,j=j,prefix=f[2],source=f[3],source_first=f[4],previous_state=int(f[5]),draw=int(f[6]),special=True)
  if success:r['success_word']=success[0][4][1];assert r['success_word']=='qo'+r['source'][1:] and stages['R']==[r['success_word']]
  r.update(raw=stages['R'],after_gallows=stages.get('H',[]),final_morphology=stages['F'],primary=None,secondary=[])
  if not eligible:r['status']='prefix_ineligible'
  else:
   gate=[x for x in rows if x[0]=='G'];assert len(gate)==1;g=gate[0][4]
   if g[:2]==['false','false']:r['status']='group_rejected';assert not any(x[0]=='W' for x in rows)
   else:
    slots=[]
    for i,w in enumerate(stages['F']):
     ww=[x[4] for x in rows if x[0]=='W' and int(x[4][0])==i];dd=[x[4] for x in rows if x[0]=='D' and int(x[4][0])==i];aa=[x for x in rows if x[0] in ('A','X') and int(x[4][0])==i];assert len(ww)==len(dd)==len(aa)==1;assert ww[0][1]==w and dd[0][1]==aa[0][4][1];slot=dict(slot=i,before=w,available=int(ww[0][2]),after=dd[0][1],accepted=aa[0][0]=='A');assert slot['accepted']==(slot['available']>=len(slot['after']))
     if slot['accepted']:slot['word_index']=int(aa[0][4][2])
     slots.append(slot)
    r['primary']=slots[0];r['secondary']=slots[1:];r['status']='primary_emitted' if slots[0]['accepted'] else 'primary_space_rejected'
  details.append(r)
 assert details==readgz(out/f'special_proposals_{seed}.jsonl.gz');proposal_count+=len(details);c=Counter(r['status'] for r in details);primary=[r['primary'] for r in details if r['primary'] and r['primary']['accepted']];secondary=[s for r in details for s in r['secondary'] if s['accepted']];s=dict(seed=seed,lines=len(lines),source_iterations=len(source_events),morphology_calls=len(calls),prefix_proposals=len(allp),ordinary_proposals=len(allp)-len(details),special_proposals=len(details),bins=bins,statuses={k:c[k] for k in ('prefix_ineligible','group_rejected','primary_space_rejected','primary_emitted')},successful_special=sum('success_word' in r for r in details),primary_emitted=len(primary),primary_q_start=sum(s['after'].startswith('q') for s in primary),primary_trim_changed=sum(s['before']!=s['after'] for s in primary),secondary_slots=sum(len(r['secondary']) for r in details),secondary_emitted=len(secondary),secondary_q_start=sum(s['after'].startswith('q') for s in secondary),total_emitted_words=sum(len(l['words']) for l in lines),unresolved_special=0);assert s==next(x for x in analysis['seeds'] if x['seed']==seed);assert bins==oldbins[seed]['bins'] and len(details)==oldbins[seed]['special_q_proposals']
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_prefix_lineage');stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite);(out/'tests.txt').write_text(stream.getvalue(),encoding='utf-8');assert result.wasSuccessful()
dump(out/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha('tools/verify_prefix_lineage.py'),tests=result.testsRun,prior_unique_hash_checks=len(prior),source_files=len(m['sources']),marked_insertions=insertions,events=event_count,special_proposal_chains=proposal_count,emitted_words=emission_count,output_replays=len(m['runs']),main_holdout_used=False));print(load(out/'validation.json'))
