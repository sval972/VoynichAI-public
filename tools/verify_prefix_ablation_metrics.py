"""Independent E068 pool/unit/arithmetic reconstruction, reusing the independent E015 checker."""
import gzip,json,sys,time,unittest,io
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_generator_comparison import check_priors
from tools.run_development_models import load,sha,dump
from tools.verify_window_benchmark import digest,rng,inspect_tokens,inspect_edges,summary,close
from tools.verify_unit_audit import independent_encode
O=R/'results/E068/v1/metrics';METRICS=['mean_units','distinct_fraction','unigram_entropy_bits','within_conditional_entropy_bits','raw_mi_bits','corrected_mi_bits']
def compare(a,b):
 if isinstance(a,dict):
  assert set(a)==set(b)
  for k in a:compare(a[k],b[k])
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):compare(x,y)
 elif isinstance(a,float):close(a,b)
 else:assert a==b,(a,b)
def main():
 t=time.perf_counter();check_priors();result=load(O/'results.json');assert result['status']=='complete' and not result['main_holdout_used']
 for p,h in result['provenance'].items():assert sha(p)==h,p
 for p,h in result['artifacts'].items():assert sha(O/p)==h,p
 stats={};rules=load('results/E008/v1/mapping_inventory.json');count=0
 for seed in [19,55]:
  lines=(R/f'results/E068/v1/NO_SPECIAL_{seed}/generated_only.txt').read_text(encoding='utf-8').splitlines();tokens=[line.split() for line in lines]
  pool=[{'segment_id':str(i+1),'group_id':f'generator_no_special_seed_{seed}','start':j,'content':words[j:j+4]} for i,words in enumerate(tokens) for j in range(0,4*(len(words)//4),4)]
  assert pool==load(O/f'pool_{seed}.json');fp=digest(pool);family=result['families'][str(seed)];assert family['fingerprint']==fp and family['fixed_artifact_support_pass'] and len(pool)>=256
  support={'source_segments':len(lines),'source_tokens':sum(map(len,tokens)),'candidate_windows':len(pool),'candidate_tokens':4*len(pool),'tail_tokens':sum(map(len,tokens))-4*len(pool),'source_groups_with_windows':1,'pass':False};assert support==family['support']
  samples=load(O/f'samples_{seed}.json');assert len(samples)==64 and {(x['budget'],x['sample']) for x in samples}=={(b,i) for b in [128,256] for i in range(32)}
  for row in samples:assert row['indices']==sorted(rng('E015-sample-v1',fp,row['budget'],row['sample']).sample(range(len(pool)),row['budget']))
  for unit in ['EVA','STA_IT','STA_ZL']:
   config=f'{seed}|{unit}';folder=O/config.replace('|','_');coverage=load(folder/'coverage.json');forms={x for line in tokens for x in line};assert coverage['distinct_forms']==len(forms) and coverage['all_exact'] and set(coverage['units'])==forms
   units={}
   for word in sorted(forms):
    if unit=='EVA':u=list(word)
    else:
     rr=rules[unit.split('_')[1]]['scoped_rules'];u=[x['code'] for x in independent_encode(word,rr)];inv={x['code']:x['spelling'] for x in rr};assert ''.join(inv[x] for x in u)==word
    assert u==coverage['units'][word];units[word]=u
   with gzip.open(folder/'sample_results.jsonl.gz','rt',encoding='utf-8') as f:rows=[json.loads(line) for line in f]
   assert len(rows)==64;flat=[]
   for saved,sample in zip(rows,samples):
    assert (saved['budget'],saved['sample'],saved['source_groups'])==(sample['budget'],sample['sample'],1)
    chosen=[pool[i]['content'] for i in sample['indices']];uw=[[units[x] for x in win] for win in chosen]
    inspect_tokens([x for win in chosen for x in win],[x for win in uw for x in win],saved['token_statistics']);inspect_edges(uw,sample['budget'],sample['sample'],saved)
    flat.append({'budget':sample['budget'],'sample':sample['sample'],'source_groups':1,**{k:saved['token_statistics'][k] for k in METRICS if k in saved['token_statistics']},**{k:saved['edge'][k] for k in METRICS if k in saved['edge']}});count+=1
   expected={str(b):{metric:summary([x[metric] for x in flat if x['budget']==b]) for metric in METRICS} for b in [128,256]};compare(expected,load(folder/'summary.json'));stats[config]=flat;print('Verified',config,flush=True)
 compare(stats,load(O/'statistics.json'));native={k:v for k,v in load('results/E015/v1/statistics.json').items() if not k.startswith('CW|')};contrasts=[]
 for name,rows in native.items():
  unit='EVA' if name.endswith('|EVA') else 'STA_'+name.split('|')[0]
  for seed in [19,55]:
   for b in [128,256]:
    aa={r['sample']:r for r in rows if r['budget']==b};bb={r['sample']:r for r in stats[f'{seed}|{unit}'] if r['budget']==b};assert set(aa)==set(bb)==set(range(32))
    contrasts.append({'native':name,'generator':f'{seed}|{unit}','budget':b,'native_minus_generator':{metric:summary([aa[i][metric]-bb[i][metric] for i in range(32)]) for metric in METRICS}})
 compare(contrasts,load(O/'contrasts.json'));assert len(contrasts)==result['contrast_groups']==48;assert count==result['sample_analyses']==384 and result['reference_tables']==38400
 baseline=load('results/E027/v1/statistics.json');changes=[]
 for name,rows in stats.items():
  for budget in [128,256]:
   aa={r['sample']:r for r in rows if r['budget']==budget};bb={r['sample']:r for r in baseline[name] if r['budget']==budget}
   changes.append(dict(configuration=name,budget=budget,no_special_minus_base={metric:summary([aa[i][metric]-bb[i][metric] for i in range(32)]) for metric in METRICS}))
 compare(changes,load(O/'ablation_contrasts.json'))
 vp=O/'validation.json'
 if vp.exists():
  v=load(vp);assert v['results_sha256']==sha(O/'results.json') and v['verifier_sha256']==sha('tools/verify_prefix_ablation_metrics.py');assert v['test_log_sha256']==sha(O/'tests.txt');print('Repeat numerical verification passed; original validation retained');return
 suite=unittest.TestSuite()
 for pattern in ['test_window_benchmark.py','test_edge_coupling.py','test_atomic_units.py']:suite.addTests(unittest.defaultTestLoader.discover(str(R/'tests'),pattern=pattern))
 buffer=io.StringIO();test=unittest.TextTestRunner(stream=buffer,verbosity=2).run(suite)
 (O/'tests.txt').write_bytes(buffer.getvalue().encode('utf-8'))
 assert test.wasSuccessful()
 v={'status':'pass','time':datetime.now(timezone.utc).isoformat(),'sample_analyses':count,'reference_tables':38400,'contrast_groups':48,'tests':test.testsRun,'elapsed_seconds':time.perf_counter()-t,'results_sha256':sha(O/'results.json'),'verifier_sha256':sha('tools/verify_prefix_ablation_metrics.py'),'test_log_sha256':sha(O/'tests.txt')};dump(vp,v);print(v)
if __name__=='__main__':main()
