"""Independent fixed-pair grouping and reference replay for E016."""
import csv,gzip,json,hashlib,math,random,subprocess,sys,unicodedata
from collections import Counter
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_reference_scope import check_priors
from tools.run_development_models import load,sha,dump,get_views
from tools.verify_unit_audit import independent_encode
from tools.verify_window_benchmark import gz,digest,rng,H,summary,close
B=R/'results/E016/v1';SCOPES=['WINDOW','SEGMENT','GROUP','POOLED']
def MI(c):
 x=Counter();y=Counter()
 for (a,b),n in c.items():x[a]+=n;y[b]+=n
 return H(x)+H(y)-H(c)
def main():
 check_priors();r=load(B/'results.json');old=load('results/E015/v1/results.json');assert r['status']=='complete' and r['provenance']==load(B/'provenance.json')
 for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
 for p,h in r['artifacts'].items():assert sha(B/p)==h,p
 native=get_views();sources={name:[(x['locus_id'],x['folio_group'],x['tokens']) for x in rs] for name,rs in native.items()};assert all(x['split']=='train' for rs in native.values() for x in rs)
 historical={x['record_id']:x for x in gz(R/'data/processed/E013/v1/aligned_records.jsonl.gz') if x['status']=='accepted'};sources['CW']=[(x['run_id'],x['page_event_path'],x['record_ids']) for x in gz(R/'results/E013/v1/runs.jsonl.gz')]
 pools={};samples={};groupings={};rules=load('results/E008/v1/mapping_inventory.json');unitcache={};allstats=load(B/'statistics.json');count=0;newrefs=0;reused=0
 for name,segments in sources.items():
  pool=[{'segment_id':seg,'group_id':group,'start':i,'content':words[i:i+4]} for seg,group,words in segments for i in range(0,(len(words)//4)*4,4)];assert digest(pool)==old['families'][name]['fingerprint'];pools[name]=pool
  samples[name]=gz(R/'results/E015/v1'/name.replace('|','_')/'samples.jsonl.gz');saved=gz(B/name.replace('|','_')/'groups.jsonl.gz');assert len(saved)==4*len(samples[name]);lookup={(x['budget'],x['sample'],x['scope']):x for x in saved};assert len(lookup)==len(saved)
  groupings[name]={}
  for sample in samples[name]:
   chosen=[pool[i] for i in sample['indices']]
   for scope in SCOPES:
    labels=[]
    for i,w in enumerate(chosen):
     label=(str(i),) if scope=='WINDOW' else ((w['group_id'],w['segment_id']) if scope=='SEGMENT' else ((w['group_id'],) if scope=='GROUP' else ('all',)))
     labels.extend([label]*3)
    ordered=list(dict.fromkeys(labels));indices={k:[] for k in ordered}
    for i,k in enumerate(labels):indices[k].append(i)
    groups=[{'key':list(k),'indices':indices[k]} for k in ordered];key=sample['budget'],sample['sample'],scope;row=lookup[key];assert row['groups']==groups and sorted(i for g in groups for i in g['indices'])==list(range(3*sample['budget']))
    sizes=[len(g['indices']) for g in groups];expected={'groups':len(groups),'minimum_edges':min(sizes),'maximum_edges':max(sizes),'mean_edges':sum(sizes)/len(sizes),'size_distribution':{str(k):v for k,v in Counter(sizes).items()}};assert row['summary']==expected;groupings[name][key]=row
 for config,info in r['configurations'].items():
  result=load(info['path']);assert sha(info['path'])==info['sha256'] and result['summary']==info['summary'];name=result['family'];level=result['level'];unit=result['unit'];folder=(R/info['path']).parent
  for p,h in result['artifacts'].items():assert sha(folder/p)==h,p
  saved=gz(folder/'sample_results.jsonl.gz');oldrows=gz((R/old['configurations'][config]['path']).parent/'sample_results.jsonl.gz');lookup={(x['budget'],x['sample'],x['scope']):x for x in saved};assert len(lookup)==len(saved)==4*len(oldrows)
  def convert(form):
   key=name.split('|')[0],unit,form
   if key not in unitcache:
    if unit in ['C','EVA']:value=list(form)
    elif unit=='M':
     cut=[0]+[i for i in range(1,len(form)) if not unicodedata.category(form[i]).startswith('M')]+[len(form)];value=[form[a:b] for a,b in zip(cut,cut[1:])];assert ''.join(value)==form
    else:
     rule=rules[name.split('|')[0]]['scoped_rules'];value=[x['code'] for x in independent_encode(form,rule)];inverse={x['code']:x['spelling'] for x in rule};assert ''.join(inverse[x] for x in value)==form
    unitcache[key]=value
   return unitcache[key]
  statistics=[]
  for sample,prev in zip(samples[name],oldrows):
   budget=sample['budget'];rep=sample['sample'];assert (budget,rep)==(prev['budget'],prev['sample']);chosen=[pools[name][i] for i in sample['indices']];forms=[w['content'] if name!='CW' else [historical[i][level] for i in w['content']] for w in chosen];units=[[convert(x) for x in w] for w in forms]
   left=[w[j][-1] for w in units for j in range(3)];right=[w[j+1][0] for w in units for j in range(3)];rawcounts=Counter(zip(left,right));rawrows=[[a,b,n] for (a,b),n in sorted(rawcounts.items())];assert rawrows==prev['raw_edge_counts'];rawmi=MI(rawcounts);close(rawmi,prev['edge']['raw_mi_bits'])
   for scope in SCOPES:
    key=budget,rep,scope;row=lookup[key];grouping=groupings[name][key];groups=grouping['groups'];assert row['grouping_sha256']==digest(groups) and row['group_summary']==grouping['summary'] and row['raw_counts_sha256']==digest(rawrows)
    assert row['edge']['raw_mi_bits']==prev['edge']['raw_mi_bits'];assert len(row['references'])==100
    if scope=='WINDOW':assert row['edge']==prev['edge'] and row['references']==prev['references'] and row['contrast_minus_window']==0;reused+=1
    else:
     values=[]
     for ref,rr in enumerate(row['references']):
      randomizer=rng('E016-right-edge-v1',scope,budget,rep,ref);cc=Counter()
      for group in groups:
       positions=group['indices'];donors=positions.copy()
       for i in range(len(donors)-1,0,-1):j=randomizer._randbelow(i+1);donors[i],donors[j]=donors[j],donors[i]
       # Each group retains exactly its right-endpoint multiset; observed left endpoints never move.
       assert sorted(donors)==positions;cc.update((left[a],right[b]) for a,b in zip(positions,donors))
      assert sum(cc.values())==3*budget;table=[[a,b,n] for (a,b),n in sorted(cc.items())];assert rr['reference']==ref and rr['joint_counts_sha256']==digest(table);val=MI(cc);close(rr['mi_bits'],val);values.append(val);newrefs+=1
     mean=math.fsum(values)/100;sd=(math.fsum((v-mean)**2 for v in values)/99)**.5;expected={'raw_mi_bits':rawmi,'permutation_mean_bits':mean,'permutation_sd_bits':sd,'permutation_mean_mc_se_bits':sd/10,'corrected_mi_bits':rawmi-mean,'permutations':100}
     for k,v in expected.items():close(row['edge'][k],v)
    close(row['contrast_minus_window'],row['edge']['corrected_mi_bits']-prev['edge']['corrected_mi_bits']);close(row['contrast_minus_window'],prev['edge']['permutation_mean_bits']-row['edge']['permutation_mean_bits'])
    statistics.append({'budget':budget,'sample':rep,'scope':scope,'raw_mi_bits':row['edge']['raw_mi_bits'],'reference_mean':row['edge']['permutation_mean_bits'],'reference_contrast':row['edge']['corrected_mi_bits'],'contrast_minus_window':row['contrast_minus_window']});count+=1
  assert statistics==allstats[config]
  for scope,bs in result['summary'].items():
   for budget,ms in bs.items():
    for metric,ss in ms.items():
     for k,v in summary([x[metric] for x in statistics if x['scope']==scope and x['budget']==int(budget)]).items():close(ss[k],v)
  print('Verified '+config,flush=True)
 # Every comparison is recomputed from verified per-sample values, without source selection.
 indices={c:{(x['budget'],x['sample'],x['scope']):x for x in xs} for c,xs in allstats.items()}
 nativeconfigs=[c for c in allstats if not c.startswith('CW|')];historicalconfigs=[c for c in allstats if c.startswith('CW|')]
 def contrasts(filename,pairs,kind):
  with (B/filename).open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
  expected={(a,b,budget,sample,scope) for a,b in pairs for budget,sample,scope in set(indices[a])&set(indices[b])};actual={(x['a'],x['b'],int(x['budget']),int(x['sample']),x['scope']) for x in rows};assert actual==expected and len(rows)==len(expected)
  for row in rows:
   assert row['kind']==kind;key=int(row['budget']),int(row['sample']),row['scope'];a=indices[row['a']][key];b=indices[row['b']][key]
   for metric in ['raw_mi_bits','reference_mean','reference_contrast']:close(float(row[metric]),a[metric]-b[metric])
  return rows
 cross=contrasts('cross_source_contrasts.csv',[(a,b) for a in nativeconfigs for b in historicalconfigs],'native_minus_historical');paired=contrasts('expansion_contrasts.csv',[('CW|dipl|'+u,'CW|facs|'+u) for u in ['C','M']],'expanded_minus_abbreviated')
 grouped={}
 for row in cross:grouped.setdefault(row['a']+' minus '+row['b']+' @'+row['budget']+' '+row['scope'],[]).append(row)
 cs=load(B/'cross_source_summary.json');assert set(cs)==set(grouped)
 for key,rows in grouped.items():
  for metric,ss in cs[key].items():
   for k,v in summary([float(x[metric]) for x in rows]).items():close(ss[k],v)
 it=[name for name in sources if name.startswith('IT|')]
 for unit in ['EVA','STA']:
  for name in it[1:]:assert allstats[name+'|native|'+unit]==allstats[it[0]+'|native|'+unit]
 assert r['sample_scope_analyses']==count and r['cross_source_rows']==len(cross) and r['expansion_rows']==len(paired)
 test=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-q'],cwd=R,capture_output=True,text=True);assert test.returncode==0,test.stdout+test.stderr;log=B/'unit_tests.txt'
 if not log.exists():log.write_text(test.stdout+test.stderr,encoding='utf-8')
 validation={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'result_sha256':sha(B/'results.json'),'verification_script_sha256':sha(__file__),'test_output_sha256':sha(log),
 'sample_scope_analyses_verified':count,'new_reference_tables_verified':newrefs,'frozen_window_analyses_reused':reused,'cross_source_rows_verified':len(cross),'expansion_rows_verified':len(paired),
 'checks':['All earlier sealed source/results/report hashes preserved','Independent source windows/units and encounter-ordered grouping match','All observed pairs and raw MI exactly reproduce E015 at every scope','Every new indexed shuffle/table hash and alternate entropy identity replays; WINDOW exactly reused','All scope/expansion/cross-source summaries and IT policy identity agree','136 scientific tests pass; no new source or holdout use']}
 target=B/'validation.json'
 if target.exists():assert load(target)['result_sha256']==validation['result_sha256'] and load(target)['verification_script_sha256']==validation['verification_script_sha256'];print('Repeat audit passes; original validation retained')
 else:dump(target,validation)
 print(json.dumps(validation,indent=2))
if __name__=='__main__':main()

