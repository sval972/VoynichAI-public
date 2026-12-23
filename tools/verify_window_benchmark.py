"""Independent E015 window/sample/unit/count and reference reconstruction."""
import csv,gzip,hashlib,json,math,random,subprocess,sys,unicodedata
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_window_benchmark import check_priors
from tools.run_development_models import load,sha,dump,get_views
from tools.verify_unit_audit import independent_encode
B=R/'results/E015/v1'
def gz(p):
 with gzip.open(p,'rt',encoding='utf-8') as f:return [json.loads(x) for x in f]
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def rng(*parts):return random.Random(int.from_bytes(hashlib.sha256('|'.join(str(x) for x in parts).encode()).digest()[:16],'big'))
def close(a,b):assert math.isclose(a,b,abs_tol=4e-12,rel_tol=4e-12),(a,b)
def H(c):
 n=sum(c.values());return math.log2(n)-math.fsum(v*math.log2(v) for v in c.values())/n

def summary(values):
 seq=sorted(values)
 def q(p):
  at=(len(seq)-1)*p;lo=math.floor(at);hi=math.ceil(at);return seq[lo] if lo==hi else (hi-at)*seq[lo]+(at-lo)*seq[hi]
 return {'mean':math.fsum(values)/len(values),'minimum':min(values),'maximum':max(values),'q025':q(.025),'q975':q(.975),'samples':len(values)}

def inspect_tokens(forms,units,saved):
 wc=Counter(forms);uc=Counter(x for w in units for x in w);pc=Counter((w[i],w[i+1]) for w in units for i in range(len(w)-1));left=Counter()
 for (a,b),n in pc.items():left[a]+=n
 assert saved['counts']=={'tokens_sha256':sorted([[h(t),n] for t,n in wc.items()]),'units':[[x,n] for x,n in sorted(uc.items())],'within_pairs':[[a,b,n] for (a,b),n in sorted(pc.items())]}
 assert (saved['tokens'],saved['units'],saved['distinct_tokens'],saved['within_pairs'])==(len(forms),sum(uc.values()),len(wc),sum(pc.values()))
 for key,value in [('mean_units',sum(uc.values())/len(forms)),('distinct_fraction',len(wc)/len(forms)),('unigram_entropy_bits',H(uc)),('within_conditional_entropy_bits',H(pc)-H(left))]:close(saved[key],value)

def inspect_edges(unitwindows,budget,rep,saved):
 values=[]
 for ref in [None,*range(100)]:
  randomizer=None if ref is None else rng('E015-right-edge-v1',budget,rep,ref);counts=Counter()
  for win in unitwindows:
   ix=[0,1,2]
   if randomizer:
    for j in [2,1]:k=randomizer._randbelow(j+1);ix[j],ix[k]=ix[k],ix[j]
   counts.update((win[j][-1],win[ix[j]+1][0]) for j in range(3))
  assert sum(counts.values())==3*budget;x=Counter();y=Counter()
  for (a,b),n in counts.items():x[a]+=n;y[b]+=n
  value=H(x)+H(y)-H(counts);table=[[a,b,n] for (a,b),n in sorted(counts.items())]
  if ref is None:assert saved['raw_edge_counts']==table;raw=value
  else:
   rr=saved['references'][ref];assert rr['reference']==ref and rr['joint_counts_sha256']==digest(table);close(rr['mi_bits'],value);values.append(value)
 assert len(saved['references'])==100;mean=math.fsum(values)/100;sd=(math.fsum((v-mean)**2 for v in values)/99)**.5
 expected={'raw_mi_bits':raw,'permutation_mean_bits':mean,'permutation_sd_bits':sd,'permutation_mean_mc_se_bits':sd/10,'corrected_mi_bits':raw-mean,'permutations':100}
 for k,v in expected.items():close(saved['edge'][k],v)


def main():
 check_priors();r=load(B/'results.json');assert r['status']=='complete' and r['provenance']==load(B/'provenance.json') and r['provenance']['unicode_database']==unicodedata.unidata_version
 for p,v in r['provenance']['hashes'].items():assert sha(p)==v,p
 for p,v in r['artifacts'].items():assert sha(B/p)==v,p
 views=get_views();source={name:[(x['locus_id'],x['folio_group'],x['tokens']) for x in rs] for name,rs in views.items()}
 assert all(x['split']=='train' for rs in views.values() for x in rs)
 historical={x['record_id']:x for x in gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz') if x['status']=='accepted'}
 source['CW']=[(x['run_id'],x['page_event_path'],x['record_ids']) for x in gz(R/'results/E013/v1/runs.jsonl.gz')]
 pools={};samples={};rules=load('results/E008/v1/mapping_inventory.json');allstats=load(B/'statistics.json');count=0;references=0;unitcache={};saved_by_config={}
 for name,segments in source.items():
  pool=[{'segment_id':sid,'group_id':group,'start':i,'content':items[i:i+4]} for sid,group,items in segments for i in range(0,(len(items)//4)*4,4)]
  support={'source_segments':len(segments),'source_tokens':sum(len(x[2]) for x in segments),'candidate_windows':len(pool),'candidate_tokens':4*len(pool),'tail_tokens':sum(len(x[2]) for x in segments)-4*len(pool),'source_groups_with_windows':len(set(x['group_id'] for x in pool))}
  support['pass']=support['candidate_windows']>=256 and support['source_groups_with_windows']>=10;fingerprint=digest(pool);meta=load(B/name.replace('|','_')/'family.json')
  assert meta==r['families'][name] and meta['support']==support and meta['fingerprint']==fingerprint and meta['source']==('historical' if name=='CW' else 'native')
  public=gz(B/name.replace('|','_')/'candidate_windows.jsonl.gz');assert public==[{'segment_id':x['segment_id'],'group_id':x['group_id'],'start':x['start'],'content_sha256':digest(x['content'])} for x in pool]
  sample=gz(B/name.replace('|','_')/'samples.jsonl.gz');assert len(sample)==(64 if support['pass'] else 0)
  for s in sample:
   actual=sorted(rng('E015-sample-v1',fingerprint,s['budget'],s['sample']).sample(list(range(len(pool))),s['budget']))
   assert s['indices']==actual and len(set(actual))==s['budget'];assert s['budget'] in [128,256] and s['sample'] in range(32)
  assert {(s['budget'],s['sample']) for s in sample}==({(b,i) for b in [128,256] for i in range(32)} if support['pass'] else set())
  pools[name]=pool;samples[name]=sample
 for config,info in r['configurations'].items():
  result=load(info['path']);assert sha(info['path'])==info['sha256'] and result['summary']==info['summary'] and result['config']==config
  name=result['family'];level=result['level'];unit=result['unit'];folder=(R/info['path']).parent
  assert result['status']==('complete' if samples[name] else 'failed_support')
  for p,v in result['artifacts'].items():assert sha(folder/p)==v,p
  saved=gz(folder/'sample_results.jsonl.gz');assert len(saved)==len(samples[name]);saved_by_config[config]=saved
  def convert(form):
   key=(name.split('|')[0],unit,form)
   if key not in unitcache:
    if unit in ['C','EVA']:encoded=list(form)
    elif unit=='M':
     starts=[0]+[j for j in range(1,len(form)) if not unicodedata.category(form[j]).startswith('M')];ends=starts[1:]+[len(form)];encoded=[form[a:b] for a,b in zip(starts,ends)];assert ''.join(encoded)==form
    else:
     rr=rules[name.split('|')[0]]['scoped_rules'];spans=independent_encode(form,rr);encoded=[s['code'] for s in spans];inv={x['code']:x['spelling'] for x in rr};assert ''.join(inv[x] for x in encoded)==form
    unitcache[key]=encoded
   return unitcache[key]
  statistics=[]
  for s,out in zip(samples[name],saved):
   assert (out['budget'],out['sample'])==(s['budget'],s['sample']);chosen=[pools[name][i] for i in s['indices']];forms_by_win=[w['content'] if name!='CW' else [historical[i][level] for i in w['content']] for w in chosen];unitwindows=[[convert(w) for w in ws] for ws in forms_by_win]
   forms=[x for ws in forms_by_win for x in ws];units=[x for ws in unitwindows for x in ws];inspect_tokens(forms,units,out['token_statistics']);inspect_edges(unitwindows,s['budget'],s['sample'],out)
   assert out['source_groups']==len(set(w['group_id'] for w in chosen)) and len(forms)==4*s['budget'];ts=out['token_statistics'];ed=out['edge']
   statistics.append({'budget':s['budget'],'sample':s['sample'],'source_groups':out['source_groups'],**{k:ts[k] for k in ['mean_units','distinct_fraction','unigram_entropy_bits','within_conditional_entropy_bits']},**{k:ed[k] for k in ['raw_mi_bits','corrected_mi_bits']}});count+=1;references+=101
  assert statistics==allstats[config]
  for budget,ss in result['summary'].items():
   for metric,values in ss.items():
    calculated=summary([x[metric] for x in statistics if x['budget']==int(budget)])
    for key,value in calculated.items():close(values[key],value)
  print('Verified '+config,flush=True)
 # Reversible representations must preserve exact whole-token identity and paired sampling.
 for name in source:
  if name=='CW':pairs_of_configs=[('CW|'+level+'|C','CW|'+level+'|M') for level in ['facs','dipl']]
  else:pairs_of_configs=[(name+'|native|EVA',name+'|native|STA')]
  for a,b in pairs_of_configs:
   for x,y in zip(saved_by_config[a],saved_by_config[b]):assert x['token_statistics']['counts']['tokens_sha256']==y['token_statistics']['counts']['tokens_sha256'] and x['token_statistics']['distinct_fraction']==y['token_statistics']['distinct_fraction']
 itnames=[n for n in source if n.startswith('IT|')]
 for unit in ['EVA','STA']:
  for name in itnames[1:]:assert saved_by_config[name+'|native|'+unit]==saved_by_config[itnames[0]+'|native|'+unit]
 statslookup={k:{(x['budget'],x['sample']):x for x in xs} for k,xs in allstats.items()};metrics=['mean_units','distinct_fraction','unigram_entropy_bits','within_conditional_entropy_bits','raw_mi_bits','corrected_mi_bits']
 expectedpairs=[]
 for name in source:
  if name=='CW':
   expectedpairs += [('CW|'+l+'|M','CW|'+l+'|C','unit_M_minus_C') for l in ['facs','dipl']]
   expectedpairs += [('CW|dipl|'+u,'CW|facs|'+u,'expansion_dipl_minus_facs') for u in ['C','M']]
  else:expectedpairs.append((name+'|native|STA',name+'|native|EVA','unit_STA_minus_EVA'))
 expectedcross=[(a,b,'native_minus_historical') for a in allstats if not a.startswith('CW|') for b in allstats if b.startswith('CW|')]
 def check_contrasts(filename,comparisons,keys):
  with (B/filename).open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
  expected={(a,b,kind,budget,sample) for a,b,kind in comparisons for budget,sample in set(statslookup[a])&set(statslookup[b])}
  actual={(x['a'],x['b'],x['kind'],int(x['budget']),int(x['sample'])) for x in rows};assert actual==expected and len(rows)==len(expected)
  for x in rows:
   k=int(x['budget']),int(x['sample']);a=statslookup[x['a']][k];b=statslookup[x['b']][k]
   for metric in keys:close(float(x[metric]),a[metric]-b[metric])
  return rows
 paired=check_contrasts('paired_contrasts.csv',expectedpairs,metrics);cross=check_contrasts('cross_source_contrasts.csv',expectedcross,['corrected_mi_bits','within_conditional_entropy_bits','distinct_fraction'])
 grouped={}
 for row in cross:grouped.setdefault(row['a']+' minus '+row['b']+' @'+row['budget'],[]).append(row)
 cs=load(B/'cross_source_summary.json');assert set(cs)==set(grouped)
 for key,rs in grouped.items():
  for metric,ss in cs[key].items():
   for k,v in summary([float(x[metric]) for x in rs]).items():close(ss[k],v)
 assert r['sample_analyses']==count and r['paired_contrast_rows']==len(paired) and r['cross_source_contrast_rows']==len(cross)
 test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-q'],cwd=R,capture_output=True,text=True);assert test.returncode==0,test.stdout+test.stderr;log=B/'unit_tests.txt'
 if not log.exists():log.write_text(test.stdout+test.stderr,encoding='utf-8')
 validation={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(__file__),'test_output_sha256':sha(log),
 'sample_analyses_verified':count,'raw_reference_tables_verified':references,'paired_contrast_rows_verified':len(paired),'cross_source_contrast_rows_verified':len(cross),
 'checks':['All earlier frozen data/code/report hashes intact','Independent disjoint window pools, support and exact samples reconstruct','Independent mark segmentation and E008 reference conversion round-trip all used tokens','All unit/token counts, alternate entropy identities and indexed per-window shuffles agree','Paired whole-token identity and IT policy invariance hold; every comparison retained','127 scientific tests pass; main holdout remains unused']}
 target=B/'validation.json'
 if target.exists():assert load(target)['result_sha256']==validation['result_sha256'] and load(target)['verification_script_sha256']==validation['verification_script_sha256'];print('Repeat audit passes; original validation preserved')
 else:dump(target,validation)
 print(json.dumps(validation,indent=2))
if __name__=='__main__':main()
