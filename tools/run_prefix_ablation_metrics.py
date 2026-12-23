"""E068 NO_SPECIAL outputs, unchanged E027/E015 arithmetic; BASE statistics reused."""
import gzip,json,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.run_development_models import load,sha,dump
from tools.verify_generator_helpers import check_priors as older
from tools.run_window_benchmark import METRICS
from src.statistics.window_benchmark import windows,sample_indices,token_statistics,aggregate,digest
from src.statistics.edge_coupling import joint_counts,mutual_information,count_rows,summarize
from src.statistics.development_models import seeded
from src.corpus.atomic_units import UnitMap
from tools.run_unit_audit import RULES
O=R/'results/E068/v1/metrics'
def check_priors():
 older()
 for stage in ['E025','E026']:
  for p,h in load(f'results/{stage}/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
 for p,h in load('results/E026/v1/manifest.json')['artifacts'].items():assert sha(p)==h,p

def main():
 check_priors();reg=load('data/metadata/E068_preregistration.json');assert sha(reg['protocol'])==reg['sha256'];assert load('results/E068/v1/manifest.json')['status']=='run_complete';assert not O.exists(),'Preserve completed/partial study';O.mkdir(parents=True);t=time.perf_counter()
 paths=['experiments/E068_prefix_ablation_protocol_v1.md','tools/run_prefix_ablation_metrics.py','results/E027/v1/statistics.json','data/metadata/E068_preregistration.json','src/statistics/window_benchmark.py','src/statistics/edge_coupling.py','src/statistics/development_models.py','src/corpus/atomic_units.py','results/E015/v1/statistics.json','results/E015/v1/results.json','results/E008/v1/mapping_inventory.json']+['data/raw/E008_sources/'+RULES[x] for x in ['IT','ZL']]+[f'results/E068/v1/NO_SPECIAL_{seed}/generated_only.txt' for seed in [19,55]]
 prov={p:sha(p) for p in paths};dump(O/'provenance.json',prov);stats={};metadata={}
 for seed in [19,55]:
  text=(R/f'results/E068/v1/NO_SPECIAL_{seed}/generated_only.txt').read_text(encoding='utf-8').splitlines()
  segments=[{'segment_id':str(i),'group_id':f'generator_no_special_seed_{seed}','content':line.split()} for i,line in enumerate(text,1)]
  pool,support,fp=windows(segments);assert len(text)==1199 and len(pool)>=256
  assert support['source_groups_with_windows']==1 and support['pass']==False
  dump(O/f'pool_{seed}.json',pool);metadata[str(seed)]={'fingerprint':fp,'support':support,'fixed_artifact_support_pass':len(pool)>=256}
  samples=[{'budget':b,'sample':rep,'indices':sample_indices(len(pool),fp,b,rep)} for b in [128,256] for rep in range(32)];dump(O/f'samples_{seed}.json',samples)
  for unit in ['EVA','STA_IT','STA_ZL']:
   config=f'{seed}|{unit}';folder=O/config.replace('|','_');folder.mkdir();mapper=None if unit=='EVA' else UnitMap.read(R/'data/raw/E008_sources'/RULES[unit.split('_')[1]])
   cache={}
   for form in sorted({x for w in pool for x in w['content']}|{x for s in segments for x in s['content']}):
    u=list(form) if mapper is None else mapper.encode(form)[0]
    assert u and (''.join(u) if mapper is None else mapper.decode(u))==form
    cache[form]=u
   dump(folder/'coverage.json',{'distinct_forms':len(cache),'all_exact':True,'units':cache})
   rows=[];flat=[]
   for sample in samples:
    b=sample['budget'];rep=sample['sample'];chosen=[pool[i]['content'] for i in sample['indices']];uw=[[cache[x] for x in w] for w in chosen]
    ts=token_statistics([x for w in chosen for x in w],[x for w in uw for x in w]);lines=[([w[i][-1] for i in range(3)],[w[i+1][0] for i in range(3)]) for w in uw];counts=joint_counts(lines);raw=mutual_information(counts);refs=[]
    for j in range(100):
     cc=joint_counts(lines,seeded('E015-right-edge-v1',b,rep,j));refs.append({'reference':j,'mi_bits':mutual_information(cc),'joint_counts_sha256':digest(count_rows(cc))})
    edge=summarize(raw,[r['mi_bits'] for r in refs]);row={'budget':b,'sample':rep,'source_groups':1,'token_statistics':ts,'edge':edge,'raw_edge_counts':count_rows(counts),'references':refs};rows.append(row)
    flat.append({'budget':b,'sample':rep,'source_groups':1,**{k:ts[k] for k in METRICS if k in ts},**{k:edge[k] for k in METRICS if k in edge}})
   data=''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows).encode();(folder/'sample_results.jsonl.gz').write_bytes(gzip.compress(data,compresslevel=3,mtime=0));stats[config]=flat
   dump(folder/'summary.json',{str(b):{m:aggregate([r[m] for r in flat if r['budget']==b]) for m in METRICS} for b in [128,256]})
   dump(O/'progress.json',{'status':'running','completed':list(stats)});print('Complete',config,flush=True)
 native={k:v for k,v in load('results/E015/v1/statistics.json').items() if not k.startswith('CW|')};contrasts=[]
 for name,rows in native.items():
  unit='EVA' if name.endswith('|EVA') else 'STA_'+name.split('|')[0]
  for seed in [19,55]:
   gen=stats[f'{seed}|{unit}']
   for b in [128,256]:
    aa={r['sample']:r for r in rows if r['budget']==b};bb={r['sample']:r for r in gen if r['budget']==b};assert set(aa)==set(bb)==set(range(32))
    contrasts.append({'native':name,'generator':f'{seed}|{unit}','budget':b,'native_minus_generator':{metric:aggregate([aa[i][metric]-bb[i][metric] for i in range(32)]) for metric in METRICS}})
 base=load('results/E027/v1/statistics.json');changes=[]
 for name,rows in stats.items():
  for budget in [128,256]:
   aa={r['sample']:r for r in rows if r['budget']==budget};bb={r['sample']:r for r in base[name] if r['budget']==budget};assert set(aa)==set(bb)==set(range(32))
   changes.append(dict(configuration=name,budget=budget,no_special_minus_base={metric:aggregate([aa[i][metric]-bb[i][metric] for i in range(32)]) for metric in METRICS}))
 dump(O/'ablation_contrasts.json',changes)
 dump(O/'statistics.json',stats);dump(O/'contrasts.json',contrasts)
 result={'status':'complete','provenance':prov,'families':metadata,'configurations':list(stats),'sample_analyses':384,'reference_tables':38400,'contrast_groups':len(contrasts),'elapsed_seconds':time.perf_counter()-t,'main_holdout_used':False,'artifacts':{p.relative_to(O).as_posix():sha(p) for p in O.rglob('*') if p.is_file()}}
 dump(O/'results.json',result);print('E068 metrics complete',round(result['elapsed_seconds'],2),'seconds')
if __name__=='__main__':main()
