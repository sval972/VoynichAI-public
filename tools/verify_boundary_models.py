"""Independent E011 count/probability/generation and diagnostic reconstruction."""
import csv,gzip,hashlib,json,math,random,statistics,subprocess,sys
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_development_models import load,sha,get_views,metric_samples
from tools.run_boundary_models import check_priors
from tools.verify_unit_audit import independent_encode
from tools.verify_edge_coupling import mi,rng_for
from src.statistics.joint_models import JointModels
from src.statistics.matched_controls import fingerprint,quantile
BASE=ROOT/'results/E011/v1'
KINDS=['M2P','CTX','EDGE_EVA','EDGE_STA'];SEEDS=[20261031,20261032,20261033]
CONTRASTS=[('M2P','CTX'),('CTX','EDGE_EVA'),('CTX','EDGE_STA'),('EDGE_EVA','EDGE_STA')]
def close(a,b):assert math.isclose(float(a),float(b),abs_tol=2e-10,rel_tol=1e-10),(a,b)
def gz(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:
  for line in f:yield json.loads(line)
def csvrows(path):
 with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def seed(*parts):return random.Random(int.from_bytes(hashlib.sha256('|'.join(map(str,parts)).encode()).digest()[:16],'big'))
def key0(previous,n,j,total):return (min(len(previous),3),min(n,3),'second' if j==1 else ('last' if j+1==total else 'middle'))

class Replay:
 def __init__(self,snapshot,canonical):
  self.s=snapshot;self.b=snapshot['baseline'];self.a=self.b['alphabet'];self.canonical=canonical;self.cache={};self.firstcache={}
  self.bt={k:{tuple(x['context']):x['counts'] for x in v} for k,v in self.b['context_counts'].items()}
  self.et={k:{tuple(x['context']):x['counts'] for x in v} for k,v in snapshot['boundary_tables'].items()}
  uni=self.b['unigram'];den=sum(uni.values())+self.b['alpha']*len(self.a);self.u=[(uni.get(c,0)+self.b['alpha'])/den for c in self.a]
 def mix(self,counts,prior,strength):return [(counts.get(c,0)+strength*p)/(sum(counts.values())+strength) for c,p in zip(self.a,prior)]
 def baseprob(self,prefix,n):
  pos=(int(not prefix),min(n-len(prefix)-1,2));p=prefix[-1] if prefix else '^';pp=prefix[-2] if len(prefix)>1 else '^';key=(pp,p,*pos)
  if key not in self.cache:
   q=self.u
   for kind,ctx in [('M1',(p,)),('M1P',(p,*pos)),('M2P',key)]:q=self.mix(self.bt[kind].get(ctx,{}),q,self.b['backoff_strength'])
   self.cache[key]=q
  return self.cache[key]
 def first(self,kind,previous,n,j,total):
  base=self.baseprob('',n)
  if kind=='M2P' or j==0:return base,{'context':None,'count':None,'context_control_count':None,'backoff':False}
  key=key0(previous,n,j,total)
  if kind=='EDGE_EVA':key+=previous[-1],
  elif kind=='EDGE_STA':key+=self.canonical(previous)[-1],
  ck=kind,key
  if ck not in self.firstcache:
   c0=self.et['CTX'].get(key[:3],{});q=self.mix(c0,base,self.s['strength']);ct=self.et[kind].get(key,{})
   if kind!='CTX':q=self.mix(ct,q,self.s['strength'])
   self.firstcache[ck]=(q,{'context':list(key),'count':sum(ct.values()),'context_control_count':sum(c0.values()),'backoff':not bool(ct)})
  return self.firstcache[ck]
 def score(self,word,kind,previous,j,total):
  q,detail=self.first(kind,previous,len(word),j,total);ps=[q[self.a.index(word[0])]]
  for i,c in enumerate(word[1:],1):ps.append(self.baseprob(word[:i],len(word))[self.a.index(c)])
  return -math.fsum(math.log2(p) for p in ps),ps,detail
 def draw(self,n,kind,previous,j,total,rng):
  word=''
  for i in range(n):
   ps=self.first(kind,previous,n,j,total)[0] if i==0 else self.baseprob(word,n);pick=rng.random();acc=0.;chosen=self.a[-1]
   for c,p in zip(self.a,ps):
    acc+=p
    if pick<acc:chosen=c;break
   word+=chosen
  return word

def verify_view(name,records,folds,data,directory):
 for p,h in data['artifacts'].items():assert sha(directory/p)==h,p
 namespace=fingerprint([r['tokens'] for r in records]);assert namespace==data['namespace'];idx={r['locus_id']:r for r in records}
 rules=load('results/E008/v1/mapping_inventory.json')[name.split('|')[0]]['scoped_rules'];cache={}
 def canonical(word):
  if word not in cache:cache[word]=[s['code'] for s in independent_encode(word,rules)]
  return cache[word]
 snapshots=list(gz(directory/'fit_counts.jsonl.gz'));assert len(snapshots)==5 and {x['fold'] for x in snapshots}==set(range(5))
 models={};vocabularies={};capacities={}
 for s in snapshots:
  fold=s['fold'];fit=[r for r in records if folds[r['folio_group']]!=fold];evaluation=[r for r in records if folds[r['folio_group']]==fold]
  assert s['fit_groups']==sorted({r['folio_group'] for r in fit}) and s['evaluation_groups']==sorted({r['folio_group'] for r in evaluation})
  assert s['fit_locus_ids']==[r['locus_id'] for r in fit] and s['evaluation_locus_ids']==[r['locus_id'] for r in evaluation]
  assert not set(s['fit_groups'])&set(s['evaluation_groups']) and all(r['split']=='train' for r in records)
  tokens=[t for r in fit for t in r['tokens']];base=JointModels(tokens);assert s['baseline']==json.loads(json.dumps(base.snapshot()))
  vocabularies[fold]=set(tokens);tables={k:defaultdict(Counter) for k in KINDS[1:]}
  for r in fit:
   for j in range(1,len(r['tokens'])):
    previous,word=r['tokens'][j-1:j+1];k=key0(previous,len(word),j,len(r['tokens']));tables['CTX'][k][word[0]]+=1
    tables['EDGE_EVA'][k+(previous[-1],)][word[0]]+=1;tables['EDGE_STA'][k+(canonical(previous)[-1],)][word[0]]+=1
  for k,t in tables.items():assert {tuple(x['context']):x['counts'] for x in s['boundary_tables'][k]}==dict(t)
  assert s['strength']==20 and s['alphabet']==list(base.alphabet)
  models[fold]=Replay(s,canonical)
  for kind in KINDS:
   used=[] if kind=='M2P' else (['CTX'] if kind=='CTX' else ['CTX',kind]);rows=sum(len(tables[k]) for k in used);cells=sum(len(v) for k in used for v in tables[k].values());b=base.complexity('M2P')
   capacities[kind,fold]={**b,'extra_context_rows':rows,'extra_nonzero_cells':cells,'extra_nominal_parameter_bound':rows*24,'combined_nominal_parameter_bound':b['total_nominal_parameter_bound']+rows*24}
 sums=defaultdict(lambda:[[],0,0,[],0]);support=defaultdict(lambda:[0,0,0]);seen=set()
 for row in gz(directory/'token_predictions.jsonl.gz'):
  kind,fold,locus,j=row['model'],row['fold'],row['locus_id'],row['token_index'];r=idx[locus];key=kind,locus,j
  assert kind in KINDS and key not in seen and folds[r['folio_group']]==fold and row['folio_group']==r['folio_group'];seen.add(key)
  word=r['tokens'][j];previous=r['tokens'][j-1] if j else None
  assert row['token']==word and row['length']==len(word) and row['previous_token']==previous
  bits,ps,detail=models[fold].score(word,kind,previous,j,len(r['tokens']));close(bits,row['nll_bits'])
  assert len(ps)==len(row['detail']['probabilities'])
  for a,b in zip(ps,row['detail']['probabilities']):close(a,b)
  for k,x in detail.items():assert row['detail'][k]==x
  first=-math.log2(ps[0]);close(first,row['detail']['first_nll_bits']);a=sums[kind,r['folio_group']];a[0].append(bits);a[1]+=len(word);a[2]+=1
  if j:
   a[3].append(first);a[4]+=1
   if kind!='M2P':
    q=support[kind];q[0]+=1;q[1]+=detail['count']==0;q[2]+=detail['context_control_count']==0
 assert len(seen)==4*sum(len(r['tokens']) for r in records)
 assert data['context_support']=={k:{'evaluated_boundaries':x[0],'zero_target_context':x[1],'zero_control_context':x[2]} for k,x in support.items()}
 table=csvrows(directory/'folio_scores.csv');assert len(table)==len(sums)
 for row in table:
  a=sums[row['model'],row['folio_group']]
  for k,x in {'nll_bits':math.fsum(a[0]),'characters':a[1],'tokens':a[2],'first_nll_bits':math.fsum(a[3]),'boundaries':a[4],
    'bits_per_character':math.fsum(a[0])/a[1],'bits_per_boundary':math.fsum(a[3])/a[4],'fold':folds[row['folio_group']]}.items():close(row[k],x)
 for kind,p in data['prediction'].items():
  a=[v for (k,g),v in sums.items() if k==kind]
  for key,x in {'folio_groups':len(a),'characters':sum(x[1] for x in a),'tokens':sum(x[2] for x in a),'boundaries':sum(x[4] for x in a),
    'folio_weighted_bits':math.fsum(math.fsum(x[0])/x[1] for x in a)/len(a),'character_weighted_bits':math.fsum(math.fsum(x[0]) for x in a)/sum(x[1] for x in a),
    'folio_weighted_boundary_bits':math.fsum(math.fsum(x[3])/x[4] for x in a)/len(a),'boundary_weighted_bits':math.fsum(math.fsum(x[3]) for x in a)/sum(x[4] for x in a)}.items():close(p[key],x)
 prior=load(data['reference_diagnostics_path'])
 for k,x in prior['prediction']['M2P'].items():close(x,data['prediction']['M2P'][k])
 caprows=csvrows(directory/'capacity.csv');assert len(caprows)==20
 for row in caprows:
  for k,x in capacities[row['model'],int(row['fold'])].items():close(row[k],x)
 groups=sorted({r['folio_group'] for r in records});scoreidx={(x['model'],x['folio_group']):x for x in table};delta=csvrows(directory/'paired_folio_differences.csv');assert len(delta)==8*len(groups)
 for base,candidate in CONTRASTS:
  rng=seed('E011-bootstrap-v1',namespace,base,candidate);indices=[[rng.randrange(len(groups)) for _ in groups] for _ in range(2000)]
  for endpoint in ['bits_per_boundary','bits_per_character']:
   vs=[float(scoreidx[base,g][endpoint])-float(scoreidx[candidate,g][endpoint]) for g in groups]
   for g,value in zip(groups,vs):
    row=next(x for x in delta if (x['baseline'],x['candidate'],x['endpoint'],x['folio_group'])==(base,candidate,endpoint,g));close(row['improvement_bits'],value)
   cc=next(x for x in data['paired_contrasts'] if (x['baseline'],x['candidate'],x['endpoint'])==(base,candidate,endpoint))
   draws=[math.fsum(vs[i] for i in draw)/len(groups) for draw in indices];close(cc['mean_folio_improvement_bits'],math.fsum(vs)/len(vs))
   for a,b in zip(cc['fixed_score_folio_resampling_2.5_97.5'],[quantile(draws,.025),quantile(draws,.975)]):close(a,b)
 rngs={(fold,k,s):seed('E011-generate-v1',namespace,fold,k,s) for fold in range(5) for k in KINDS[1:] for s in SEEDS}
 pools=defaultdict(dict);novelty=defaultdict(lambda:[0,0]);gseen=set();generated=0
 for row in gz(directory/'generated_loci.jsonl.gz'):
  kind,s,fold,locus=row['model'],row['seed'],row['fold'],row['locus_id'];r=idx[locus];key=kind,s,locus
  assert kind in KINDS[1:] and s in SEEDS and key not in gseen and folds[r['folio_group']]==fold;gseen.add(key)
  lengths=list(map(len,r['tokens']));assert row['original_lengths']==lengths and row['folio_group']==r['folio_group']
  assert len(row['tokens'])==len(row['novel_to_fit'])==len(lengths);line=[]
  for j,(n,word,novel) in enumerate(zip(lengths,row['tokens'],row['novel_to_fit'])):
   actual=models[fold].draw(n,kind,line[-1] if line else None,j,len(lengths),rngs[fold,kind,s]);assert word==actual and len(word)==n
   assert novel==(word not in vocabularies[fold]);line.append(actual);a=novelty[kind,s];a[0]+=1;a[1]+=novel;generated+=1
  pools[kind,s][locus]=line
 assert len(gseen)==9*len(records) and len(pools)==9
 metricrows=csvrows(directory/'generation_metric_samples.csv');assert len(metricrows)==9*160
 for (kind,s),pool in pools.items():
  assert set(pool)==set(idx);stats,rows=metric_samples([' '.join(pool[r['locus_id']]) for r in records]);d=data['generation_diagnostics'][kind+'|'+str(s)];assert d['metrics']==stats
  n,novel=novelty[kind,s];assert d['novelty']['tokens']==n and d['novelty']['novel_tokens']==novel;close(d['novelty']['novel_fraction'],novel/n)
  actual=[r for r in metricrows if r['construction']==kind and int(r['seed'])==s];assert len(actual)==len(rows)
  for a,b in zip(actual,rows):
   for k,x in b.items():
    if isinstance(x,(int,float)):close(a[k],x)
    else:assert a[k]==x
 # Independently derive original edges from regenerated words; replay every pair reference.
 edges={}
 for (kind,s),pool in pools.items():
  for representation in ['EVA','STA']:
   lines=[]
   for r in records:
    units=[list(w) if representation=='EVA' else canonical(w) for w in pool[r['locus_id']]]
    lines.append(([u[-1] for u in units[:-1]],[u[0] for u in units[1:]]))
   edges[kind,s,representation]=lines
 measured=defaultdict(dict);cells={};ctables=0
 for row in gz(directory/'edge_joint_counts.jsonl.gz'):
  key=row['model'],row['seed'],row['representation'];rep=row['replicate'];assert rep in range(-1,100) and rep not in measured[key]
  counts=Counter();rng=rng_for(namespace,rep)
  for left,right in edges[key]:
   positions=list(range(len(right)))
   if rep>=0:
    for i in range(len(positions)-1,0,-1):
     j=rng._randbelow(i+1);positions[i],positions[j]=positions[j],positions[i]
   for a,j in zip(left,positions):counts[a,right[j]]+=1
  actual={(a,b):n for a,b,n in row['counts']};assert len(actual)==len(row['counts']) and actual==counts
  value=mi(counts);close(value,row['mi_bits']);measured[key][rep]=value;ctables+=1
  if rep==-1:cells[key]=len(counts)
 assert ctables==18*101 and len(measured)==18
 per=csvrows(directory/'edge_permutation_statistics.csv');assert len(per)==1800;eseen=set()
 for row in per:
  key=row['model'],int(row['seed']),row['representation'];rep=int(row['replicate']);assert rep in range(100) and (*key,rep) not in eseen;eseen.add((*key,rep));close(row['mi_bits'],measured[key][rep])
 edgecsv=csvrows(directory/'edge_summary.csv');assert len(edgecsv)==len(data['edge_diagnostics'])==18
 reference=load(data['reference_edge_path']);obs={x['representation']:x['corrected_mi_bits'] for x in reference['summary'] if x['model']=='observed'}
 for row,saved in zip(data['edge_diagnostics'],edgecsv):
  key=row['model'],row['seed'],row['representation'];mm=measured[key];assert set(mm)==set(range(-1,100));vv=[mm[i] for i in range(100)];mean=statistics.mean(vv);sd=statistics.stdev(vv);cor=mm[-1]-mean
  expected={'boundaries':sum(len(r['tokens'])-1 for r in records),'raw_occupied_cells':cells[key],'raw_mi_bits':mm[-1],'permutation_mean_bits':mean,
    'permutation_sd_bits':sd,'permutation_mean_mc_se_bits':sd/10,'corrected_mi_bits':cor,'permutations':100,'observed_minus_generated_corrected_bits':obs[row['representation']]-cor}
  for k,x in expected.items():close(row[k],x);close(saved[k],x)
  for k in ['model','seed','representation']:assert str(row[k])==saved[k]
 return {'scored_token_rows':len(seen),'generated_tokens_replayed':generated,'metric_rows_replayed':len(metricrows),'edge_tables_reconstructed':ctables,'folds':5}

def main():
 check_priors();root=load(BASE/'results.json');assert root['status']=='complete' and root['provenance']==load(BASE/'provenance.json')
 for p,h in root['provenance']['hashes'].items():assert sha(p)==h,p
 views=get_views();folds=load('data/metadata/E005_development_folds.json')['folds'];checked={};details={}
 for name,records in views.items():
  v=root['views'][name];assert sha(v['result_path'])==v['sha256'];data=load(v['result_path']);details[name]=data
  assert data['prediction']==v['prediction'] and data['paired_contrasts']==v['paired_contrasts']
  checked[name]=verify_view(name,records,folds,data,(ROOT/v['result_path']).parent);print('Verified '+name,flush=True)
 for policy in ['uncertain-join-v1','uncertain-split-v1']:
  for k in ['prediction','paired_contrasts','context_support','generation_diagnostics','edge_diagnostics']:assert details['IT|strict-v1'][k]==details['IT|'+policy][k]
 tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,capture_output=True,text=True);assert tests.returncode==0,tests.stdout+tests.stderr
 output={'status':'pass','verified_at':datetime.now(timezone.utc).isoformat(),'views':checked,'result_sha256':sha(BASE/'results.json'),
  'verification_script_sha256':sha('tools/verify_boundary_models.py'),'checks':['Earlier frozen artifacts and train-folio isolation preserved',
  'Every boundary fitting count, first-character and full-surface probability reconstructs','Every generated character replays from independently computed probabilities and own prior output',
  'All recurrence/novelty metrics and edge/permutation tables reconstruct','All paired score resamples, support and capacity rows checked; IT views identical; 88 scientific tests pass']}
 if (BASE/'validation.json').exists():
  prior=load(BASE/'validation.json')
  for k in ['result_sha256','verification_script_sha256']:assert prior[k]==output[k]
  assert sha(BASE/'unit_tests.txt')==prior['test_output_sha256'];output['repeat_audit_read_only']=True
 else:
  (BASE/'unit_tests.txt').write_text(tests.stdout+tests.stderr,encoding='utf-8');output['test_output_sha256']=sha(BASE/'unit_tests.txt')
  (BASE/'validation.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(output,indent=2))
if __name__=='__main__':main()
