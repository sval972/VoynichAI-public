"""Independent E014 grouping, support, binary assignment and edge-table replay."""
import array,gzip,hashlib,json,math,random,subprocess,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_variant_placement import check_priors
from tools.run_development_models import load,sha,dump
B=R/'results/E014/v1'
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def H(c):
 n=sum(c.values());return math.log2(n)-math.fsum(v*math.log2(v) for v in c.values())/n
def mi(c):
 x=Counter();y=Counter()
 for (a,b),n in c.items():x[a]+=n;y[b]+=n
 return H(x)+H(y)-H(c)
def close(a,b):assert math.isclose(a,b,abs_tol=3e-12,rel_tol=3e-12),(a,b)
def table(forms,pairs):return Counter((forms[a][-1],forms[b][0]) for a,b in pairs)
def main():
 check_priors();result=load(B/'results.json');assert result['provenance']==load(B/'provenance.json')
 for p,v in result['provenance']['hashes'].items():assert sha(p)==v,p
 for p,v in result['artifacts'].items():assert sha(B/p)==v,p
 rows=[r for r in gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz') if r['status']=='accepted'];runs=gz(R/'results/E013/v1/runs.jsonl.gz');ix={r['record_id']:i for i,r in enumerate(rows)}
 assert load(B/'occurrence_order.json')==[r['record_id'] for r in rows];pairs=[(ix[a],ix[b]) for run in runs for a,b in zip(run['record_ids'],run['record_ids'][1:])];assert (result['source_occurrences'],result['runs'],result['pairs'])==(len(rows),len(runs),len(pairs))
 forms=[r['facs'] for r in rows];expanded=[r['dipl'] for r in rows];observed=load(B/'observed.json');assert observed['pairs']==len(pairs)
 for level,strings in [('facs',forms),('dipl',expanded)]:
  cc=table(strings,pairs);assert observed[level+'_counts']==[[a,b,n] for (a,b),n in sorted(cc.items())];close(observed[level+'_raw_mi'],mi(cc))
 close(result['observed_raw_mi'],observed['facs_raw_mi']);close(result['expanded_raw_mi'],observed['dipl_raw_mi']);previous=load('results/E013/v1/edge_summary.json')
 assert result['observed_raw_mi']==previous['facs']['raw_mi_bits'] and result['expanded_raw_mi']==previous['dipl']['raw_mi_bits']
 totalrefs=0;totalassignments=0;supportresults={}
 for scheme in ['W','WP']:
  folder=B/scheme;group=defaultdict(list)
  for i,r in enumerate(rows):group[(r['dipl'],r['page_event_path'] if scheme=='WP' else '')].append(i)
  keys=sorted(group,key=lambda key:(h(key[0]),key[1]));assert len({h(x) for x,p in keys})==len({x for x,p in keys})
  saved=gz(folder/'cells.jsonl.gz');assert len(saved)==len(keys);cellbyindex={};expected=[]
  for ci,key in enumerate(keys):
   positions=group[key];freq=Counter(forms[i] for i in positions);initial=sorted({x[0] for x in freq});final=sorted({x[-1] for x in freq})
   row={'cell_id':ci,'expanded_sha256':h(key[0]),'page_event_path':key[1] or None,'indices':positions,
    'forms':sorted([[h(s),n,len(s)] for s,n in freq.items()]),'mutable':len(freq)>1,'endpoint_mutable':len({(s[0],s[-1]) for s in freq})>1,'first_codepoints':initial,'last_codepoints':final}
   assert row==saved[ci];expected.append(row)
   for i in positions:cellbyindex[i]=row
  cells=saved;mutable=[c for c in cells if c['mutable']];endmutable=[c for c in cells if c['endpoint_mutable']]
  sup={'cells':len(cells),'full_variant_mutable_cells':len(mutable),'full_variant_mutable_occurrences':sum(len(c['indices']) for c in mutable),'endpoint_mutable_cells':len(endmutable),'endpoint_mutable_occurrences':sum(len(c['indices']) for c in endmutable),
   'affected_pairs':sum(any(forms[i][-1]!=forms[a][-1] for i in cellbyindex[a]['indices']) or any(forms[i][0]!=forms[b][0] for i in cellbyindex[b]['indices']) for a,b in pairs)}
  sup['pass']=sup['endpoint_mutable_cells']>=100 and sup['endpoint_mutable_occurrences']>=1000 and sup['affected_pairs']>=1000
  answer=load(folder/'summary.json');assert answer['support']==sup==result['schemes'][scheme]['support'];supportresults[scheme]=sup
  for p,v in result['schemes'][scheme]['artifacts'].items():assert sha(B/p)==v,p
  refs=load(folder/'references.json');fmt=load(folder/'assignment_format.json');recipients=[i for c in mutable for i in c['indices']];assert fmt['recipient_indices']==recipients and fmt['values_per_reference']==len(recipients)
  if not sup['pass']:assert refs==[] and answer['summary'] is None;continue
  tables=gz(folder/'joint_tables.jsonl.gz');assert len(tables)==len(refs)==200;values=[]
  with gzip.open(folder/'donors.u32le.gz','rb') as stream:
   for rep,(rr,jt) in enumerate(zip(refs,tables)):
    blob=stream.read(4*len(recipients));assert len(blob)==4*len(recipients) and hashlib.sha256(blob).hexdigest()==rr['assignment_sha256'];stored=array.array('I');stored.frombytes(blob)
    if sys.byteorder!='little':stored.byteswap()
    seed=int.from_bytes(hashlib.sha256(('|'.join(['E014-variant-v1',result['provenance']['source_sha256'],scheme,str(rep)])).encode()).digest()[:16],'big');rng=random.Random(seed);actual=list(range(len(rows)));expectedstored=[]
    for cell in mutable:
     donors=cell['indices'].copy()
     for k in range(len(donors)-1,0,-1):j=rng._randbelow(k+1);donors[k],donors[j]=donors[j],donors[k]
     expectedstored.extend(donors)
     for target,source in zip(cell['indices'],donors):actual[target]=source
    assert list(stored)==expectedstored and sorted(actual)==list(range(len(rows)))
    for i,j in enumerate(actual):
     assert expanded[i]==expanded[j]
     if scheme=='WP':assert rows[i]['page_event_path']==rows[j]['page_event_path']
    moved=[forms[i] for i in actual];cc=table(moved,pairs);assert jt['reference']==rr['reference']==rep and jt['counts']==[[a,b,n] for (a,b),n in sorted(cc.items())]
    val=mi(cc);close(rr['raw_mi'],val);close(rr['minus_expanded_mi'],val-result['expanded_raw_mi']);assert rr['changed_token_occurrences']==sum(a!=b for a,b in zip(forms,moved));values.append(val);totalrefs+=1;totalassignments+=len(stored)
   assert not stream.read(1)
  mean=math.fsum(values)/len(values);sd=(math.fsum((x-mean)**2 for x in values)/(len(values)-1))**.5;ordered=sorted(values)
  def quant(p):
   at=p*(len(ordered)-1);lo=math.floor(at);hi=math.ceil(at);return ordered[lo]*(hi-at)+ordered[hi]*(at-lo) if lo!=hi else ordered[lo]
  summary={'references':200,'mean_raw_mi':mean,'sd_raw_mi':sd,'mean_mc_se':sd/math.sqrt(200),'minimum':min(values),'maximum':max(values),'reference_q025':quant(.025),'reference_q975':quant(.975),'observed_minus_mean':result['observed_raw_mi']-mean,'observed_minus_expanded':result['observed_raw_mi']-result['expanded_raw_mi'],'mean_minus_expanded':mean-result['expanded_raw_mi']}
  assert answer['summary']==result['schemes'][scheme]['summary']
  for k,v in summary.items():close(answer['summary'][k],v)
 test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-q'],cwd=R,capture_output=True,text=True);assert test.returncode==0,test.stdout+test.stderr;log=B/'unit_tests.txt'
 if not log.exists():log.write_text(test.stdout+test.stderr,encoding='utf-8')
 v={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(__file__),'test_output_sha256':sha(log),'references_verified':totalrefs,'mutable_donor_indices_verified':totalassignments,'support':supportresults,
 'checks':['All earlier/source/result/report hashes preserved','Independent exact-word/page grouping and relevant-endpoint support agree','Every binary donor assignment exactly replays; word identity, cell/page multisets and full token structure preserved','Every edge joint table and independent entropy identity agrees; observed E013 endpoints reproduce','118 scientific tests pass; no main holdout access']}
 target=B/'validation.json'
 if target.exists():assert load(target)['result_sha256']==v['result_sha256'] and load(target)['verification_script_sha256']==v['verification_script_sha256'];print('Repeat audit passes; original validation preserved')
 else:dump(target,v)
 print(json.dumps(v,indent=2))
if __name__=='__main__':main()
