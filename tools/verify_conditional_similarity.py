"""Independent E022 source, donor, dynamic-programming distance and rate replay."""
import sys,json,gzip,array,hashlib,random,math,subprocess,time,re
from pathlib import Path
from functools import lru_cache
from collections import defaultdict,Counter
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_conditional_similarity import check_priors
from tools.run_development_models import load,sha,dump
from tools.verify_unit_audit import independent_encode
B=R/'results/E022/v2';EPS=3e-12;END=('equal','one','near')

def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]

def fingerprint(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def rng(*args):return random.Random(int.from_bytes(hashlib.sha256('|'.join(map(str,args)).encode()).digest()[:16],'big'))
def close(a,b):assert math.isclose(a,b,abs_tol=EPS,rel_tol=EPS),(a,b)

def compare(a,b):
 if isinstance(a,dict):
  assert a.keys()==b.keys(),(a.keys(),b.keys())
  for k in a:compare(a[k],b[k])
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):compare(x,y)
 elif isinstance(a,float):close(a,b)
 else:assert a==b,(a,b)

@lru_cache(maxsize=500000)
def distance(a,b):
 """Full Levenshtein DP, independent of production two-pointer shortcut."""
 previous=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  current=[i]
  for j,y in enumerate(b,1):current.append(min(current[j-1]+1,previous[j]+1,previous[j-1]+int(x!=y)))
  previous=current
 return previous[-1]

def sources():
 views=defaultdict(list)
 with (R/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
  for line in f:
   r=json.loads(line)
   if r['split']!='train' or r['source_id'] not in ['IT','ZL']:continue
   for policy in ['strict-v1','uncertain-join-v1','uncertain-split-v1']:
    if policy=='strict-v1':tokens=r['strict_tokens'];reasons=r['line_analysis_exclusions']
    else:
     reasons=[x for x in r['line_analysis_exclusions'] if x not in ['uncertain_space','not_plain_lowercase_eva','fewer_than_3_strict_tokens']];t=r['segments'][0]
     assert len(r['boundaries'])==len(r['segments'])-1
     for gap,part in zip(r['boundaries'],r['segments'][1:]):
      assert gap in ['certain','uncertain'];t+=('.' if gap=='certain' or policy=='uncertain-split-v1' else '')+part
     tokens=t.split('.') if re.fullmatch('[a-z]+(?:[.][a-z]+)*',t) else None
     if tokens is None:reasons.append('not_plain_lowercase_eva')
     if tokens is None or len(tokens)<3:reasons.append('fewer_than_3_policy_tokens')
    if not reasons:views[r['source_id']+'|'+policy].append({'locus_id':r['locus_id'],'folio_group':r['folio_group'],'tokens':tokens})
 for v in views.values():v.sort(key=lambda x:x['locus_id'])
 return dict(sorted(views.items()))

def prepared(rows,source,representation):
 rules=load('results/E008/v1/mapping_inventory.json')[source]['scoped_rules'];inverse={r['code']:r['spelling'] for r in rules};cache={};out=[]
 for r in rows:
  us=[]
  for token in r['tokens']:
   if token not in cache:
    cache[token]=list(token) if representation=='EVA' else [s['code'] for s in independent_encode(token,rules)]
    if representation=='STA':assert ''.join(inverse[x] for x in cache[token])==token
   us.append(cache[token])
  out.append({**r,'units':us})
 return out

def synthetic(mode,seed):
 generator=rng('E022-synthetic-v1',mode,seed);forms=[f'a{i}{j}z' for i in range(2) for j in range(4)];out=[]
 for g in range(8):
  for l in range(8):
   tokens=[]
   for i in range(8):
    if i and mode=='copy' and generator.random()<.5:word=tokens[-1]
    else:word=forms[generator.randrange(8)]
    tokens.append(word)
   out.append({'locus_id':f'g{g}l{l}','folio_group':f'g{g}','tokens':tokens,'units':[list(t) for t in tokens]})
 return out

def layout(records,scope):
 words=[];pos=[];buckets=defaultdict(list);pairs=[]
 for r in records:
  indices=[]
  for j,us in enumerate(r['units']):
   n=len(r['units']);role=('singleton' if n==1 else ('first' if j==0 else ('last' if j+1==n else 'interior')));i=len(words);indices.append(i);words.append(tuple(us));sid=r['folio_group'] if scope=='FOLIO' else r['folio_group']+'|'+r['locus_id'];buckets[(sid,role,len(us),us[0],us[-1])].append(i);pos.append((r['folio_group'],r['locus_id'],role))
  pairs.extend((a,b,r['folio_group']) for a,b in zip(indices,indices[1:]))
 cells=[]
 for key in sorted(buckets):
  ix=buckets[key];cells.append({'key':list(key),'indices':ix,'mutable':any(words[i]!=words[ix[0]] for i in ix[1:])})
 recipients=[i for c in cells if c['mutable'] for i in c['indices']];mutable=set(recipients);counts=Counter(g for a,b,g in pairs);affected=Counter(g for a,b,g in pairs if mutable.intersection([a,b]));per={g:{'pairs':counts[g],'affected_pairs':affected[g]} for g in sorted(counts)}
 support={'positions':len(words),'cells':len(cells),'mutable_cells':sum(c['mutable'] for c in cells),'mutable_positions':len(recipients),'pairs':len(pairs),'affected_pairs':sum(affected.values()),'groups':len(counts),'groups_20_affected':sum(v['affected_pairs']>=20 for v in per.values()),'per_group':per};support['pass']=support['affected_pairs']>=500 and support['groups_20_affected']>=10
 return words,pos,pairs,cells,recipients,support

def counts_and_rates(words,pairs):
 groups={g:{'pairs':0,'equal':0,'one':0,'near':0} for a,b,g in pairs}
 for a,b,g in pairs:
  d=distance(words[a],words[b]);v=groups[g];v['pairs']+=1
  if d==0:v['equal']+=1
  if d==1:v['one']+=1
  if d<=1:v['near']+=1
  assert v['near']==v['equal']+v['one']
 rates={'equal_group':{},'pair_weighted':{}}
 for e in END:
  rates['equal_group'][e]=math.fsum(v[e]/v['pairs'] for v in groups.values())/len(groups);rates['pair_weighted'][e]=sum(v[e] for v in groups.values())/sum(v['pairs'] for v in groups.values())
 return {'groups':groups,'rates':rates}

def summarize(observed,refs):
 answer={}
 for weight in ['equal_group','pair_weighted']:
  answer[weight]={}
  for e in END:
   values=[x['rates'][weight][e] for x in refs];mean=sum(values)/199;sd=(sum((x-mean)**2 for x in values)/198)**.5;o=observed['rates'][weight][e]
   answer[weight][e]={'observed':o,'reference_mean':mean,'residual':o-mean,'reference_min':min(values),'reference_max':max(values),'reference_sd':sd,'reference_mean_mc_se':sd/199**.5,'upper_rank':(1+sum(v>=o for v in values))/200,'zero_reference_variance':len(set(values))==1}
 answer['per_group']={g:{e:(v[e]-sum(ref['groups'][g][e] for ref in refs)/199)/v['pairs'] for e in END} for g,v in observed['groups'].items()};return answer

TOTAL={'configurations':0,'references':0,'donor_indices':0,'scored_pairs':0}
def verify_case(records,scope,folder,force=False):
 words,pos,pairs,cells,recipients,support=layout(records,scope);assert support==load(folder/'support.json');assert cells==gz(folder/'cells.jsonl.gz');result=load(folder/'summary.json');assert result['fingerprint']==fingerprint(records) and result['scope']==scope and result['support']==support
 fmt=load(folder/'assignment_format.json');assert fmt=={'recipients':recipients,'encoding':'uint32 little endian','per_reference':len(recipients),'references':199}
 assert result['scored']==(force or support['pass']);TOTAL['configurations']+=1
 if not result['scored']:assert not (folder/'observed.json').exists();return result
 obs=counts_and_rates(words,pairs);compare(obs,load(folder/'observed.json'));refs=gz(folder/'references.jsonl.gz');assert len(refs)==199
 with gzip.open(folder/'donors.u32le.gz','rb') as f:
  for rep,ref in enumerate(refs):
   raw=f.read(4*len(recipients));assert len(raw)==4*len(recipients);assert hashlib.sha256(raw).hexdigest()==ref['assignment_sha256'];stored=array.array('I');stored.frombytes(raw)
   if sys.byteorder!='little':stored.byteswap()
   generator=rng('E022-donors-v1',fingerprint(records),scope,rep);expected=[]
   for c in cells:
    if not c['mutable']:continue
    donor=list(c['indices'])
    for end in range(len(donor)-1,0,-1):j=generator._randbelow(end+1);donor[end],donor[j]=donor[j],donor[end]
    expected.extend(donor)
   assert expected==list(stored) and sorted(expected)==sorted(recipients);moved=list(words)
   for recipient,donor in zip(recipients,stored):
    assert pos[recipient][0]==pos[donor][0] and pos[recipient][2]==pos[donor][2]
    if scope=='LOCUS':assert pos[recipient][1]==pos[donor][1]
    assert (len(words[recipient]),words[recipient][0],words[recipient][-1])==(len(words[donor]),words[donor][0],words[donor][-1]);moved[recipient]=words[donor]
   assert all((words[a][-1],words[b][0])==(moved[a][-1],moved[b][0]) for a,b,g in pairs)
   assert ref['reference']==rep and ref['changed_identity_positions']==sum(a!=b for a,b in zip(words,moved));actual=counts_and_rates(moved,pairs);compare(actual,{'groups':ref['groups'],'rates':ref['rates']});TOTAL['references']+=1;TOTAL['donor_indices']+=len(stored);TOTAL['scored_pairs']+=len(pairs)
  assert not f.read(1)
 compare(summarize(obs,refs),result['summary']);return result

def main():
 start=time.perf_counter();check_priors()
 for p,h in load('results/E022/failed_v1/failure_manifest.json')['hashes'].items():assert sha(p)==h,p
 r=load(B/'results.json');assert r['provenance']==load(B/'provenance.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(B/p)==h,p
 synth=load(B/'synthetic_summaries.json')
 for x in synth:
  actual=verify_case(synthetic(x['mode'],x['seed']),x['scope'],R/x['path'],True);compare(actual,{k:v for k,v in x.items() if k not in ['mode','seed','path']})
  if x['seed']==15:print('Verified synthetic',x['mode'],x['scope'],round(time.perf_counter()-start,1),flush=True)
 cal={'pass':True,'scopes':{}}
 for scope in ['FOLIO','LOCUS']:
  cal['scopes'][scope]={}
  for mode in ['independent','copy']:
   rows=[x for x in synth if x['mode']==mode and x['scope']==scope];means={e:sum(x['summary']['equal_group'][e]['residual'] for x in rows)/16 for e in END};variable=any(not x['summary']['equal_group']['near']['zero_reference_variance'] for x in rows);passed=variable and (abs(means['near'])<=.02 and abs(means['equal'])<=.02 if mode=='independent' else means['near']>.02 and means['equal']>.05);cal['scopes'][scope][mode]={'datasets':len(rows),'mean_residuals':means,'variable_reference':variable,'pass':passed};cal['pass'] &= passed
 compare(cal,load(B/'calibration.json'));compare(cal,r['calibration']);assert cal['pass'],'Native replay path requires passed calibration; preserve failed output'
 views=sources();assert len(views)==6
 for name,rows in views.items():
  for rep in ['EVA','STA']:
   rec=prepared(rows,name.split('|')[0],rep);folder=B/name.replace('|','_')/rep;assert rec==gz(folder/'prepared.jsonl.gz');config={'fingerprint':fingerprint(rec),'scopes':{}}
   for scope in ['FOLIO','LOCUS']:config['scopes'][scope]=verify_case(rec,scope,folder/scope)
   compare(config,load(folder/'configuration.json'));compare(config,r['configurations'][name+'|'+rep]);print('Verified',name,rep,round(time.perf_counter()-start,1),flush=True)
 for rep in ['EVA','STA']:
  baseline=r['configurations']['IT|strict-v1|'+rep]
  for policy in ['uncertain-join-v1','uncertain-split-v1']:assert baseline==r['configurations']['IT|'+policy+'|'+rep]
 preserved=0
 for old in (R/'results/E022/v1').glob('*/*/configuration.json'):
  new=B/old.relative_to(R/'results/E022/v1');compare(load(old),load(new));preserved+=1
  for scope in ['FOLIO','LOCUS']:
   a=old.parent/scope/'donors.u32le.gz';b=new.parent/scope/'donors.u32le.gz'
   if a.exists():
    with gzip.open(a,'rb') as af,gzip.open(b,'rb') as bf:assert af.read()==bf.read()
 assert preserved==8;TOTAL['preserved_v1_configurations']=preserved
 result=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],capture_output=True,text=True,cwd=R);log=result.stdout+result.stderr;assert result.returncode==0,log;assert 'Ran 188 tests' in log
 v={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha('tools/verify_conditional_similarity.py'),'counts':TOTAL,'independent_methods':['Training-only policies reconstructed from preserved loci','Independent STA span packing and round trips','Separate strata/support and Fisher-Yates replay','Full DP edit distances and every group count/rate','Per-position endpoint/length/role, group membership and exact edge-pair preservation','Synthetic calibration and identical IT policies'],'elapsed_seconds':time.perf_counter()-start}
 if (B/'validation.json').exists():print('Repeat verification passed; original files preserved',v);return
 (B/'unit_tests.txt').write_text(log,encoding='utf-8');v['test_output_sha256']=sha(B/'unit_tests.txt');dump(B/'validation.json',v);print(v)
if __name__=='__main__':main()
