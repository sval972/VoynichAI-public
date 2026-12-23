"""Run E010 on immutable out-of-fold generations and training views."""
import argparse,gzip,json,math,platform,sys,time,traceback
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.edge_coupling import edges,joint_counts,mutual_information,summarize,count_rows
from src.statistics.development_models import seeded,ALPHABET
from src.statistics.matched_controls import fingerprint
from src.corpus.atomic_units import UnitMap
from tools.run_development_models import load,sha,dump,csv_write,json_line,get_views
from tools.run_surface_models import check_priors as older
from tools.run_unit_audit import RULES
SPECS=[('E006',['M2P','M2P_LEX'],[20261011,20261012,20261013]),('E009',['SU','S1P'],[20261021,20261022,20261023])]
REPS=100

def check_priors():
    older();r=load('results/E009/v1/results.json')
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    for v in r['views'].values():
        assert sha(v['result_path'])==v['sha256'];d=load(v['result_path'])
        for p,h in d['artifacts'].items():assert sha(Path(v['result_path']).parent/p)==h,p
    for p,h in load('results/E009/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def generated_path(experiment,name):return 'results/'+experiment+'/v1/'+name.replace('|','_')+'/generated_loci.jsonl.gz'

def get_pools(name,records,folds):
    index={r['locus_id']:r for r in records};assert len(index)==len(records)
    assert all(r['split']=='train' and r['folio_group'] in folds for r in records)
    pools={('observed',0):[r['tokens'] for r in records]}
    for experiment,kinds,seeds in SPECS:
        found={(k,s):{} for k in kinds for s in seeds}
        with gzip.open(ROOT/generated_path(experiment,name),'rt',encoding='utf-8') as f:
            for line in f:
                row=json.loads(line);key=row['model'],row['seed']
                if key not in found:continue
                locus=row['locus_id'];assert locus in index and locus not in found[key]
                original=index[locus]
                assert row['folio_group']==original['folio_group'] and row['fold']==folds[original['folio_group']]
                assert row['original_lengths']==list(map(len,original['tokens']))==list(map(len,row['tokens']))
                assert all(t and set(t)<=set(ALPHABET) for t in row['tokens'])
                found[key][locus]=row['tokens']
        for key,items in found.items():
            assert set(items)==set(index)
            pools[key]=[items[r['locus_id']] for r in records]
    assert len(pools)==13;return pools

def run_view(name,records,folds,out):
    out.mkdir();namespace=fingerprint([r['tokens'] for r in records]);pools=get_pools(name,records,folds)
    mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/RULES[name.split('|')[0]])
    # Reuse canonical conversions only within this view; no latent-path edges.
    cache={}
    class CachedMap:
        def encode(self,token):
            if token not in cache:cache[token]=mapper.encode(token)[0]
            return cache[token],None
    totals={'loci':len(records),'tokens':sum(len(r['tokens']) for r in records),
      'boundaries':sum(max(0,len(r['tokens'])-1) for r in records),
      'loci_with_two_or_more_boundaries':sum(len(r['tokens'])>=3 for r in records),
      'movable_boundaries':sum(len(r['tokens'])-1 for r in records if len(r['tokens'])>=3),
      'folio_groups':len({r['folio_group'] for r in records})}
    summaries=[];replicates=[]
    with gzip.open(out/'locus_edges.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as ef,gzip.open(out/'joint_counts.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as cf:
        for (model,seed),tokens_by_locus in pools.items():
            for representation in ['EVA','STA']:
                lines=[edges(tokens,None if representation=='EVA' else CachedMap()) for tokens in tokens_by_locus]
                for r,(left,right) in zip(records,lines):
                    json_line(ef,{'model':model,'seed':seed,'representation':representation,'locus_id':r['locus_id'],
                      'folio_group':r['folio_group'],'fold':folds[r['folio_group']],'original_lengths':list(map(len,r['tokens'])),
                      'left':left,'right':right})
                values=[]
                for rep in [-1,*range(REPS)]:
                    counts=joint_counts(lines,None if rep==-1 else seeded('E010-right-edge-v1',namespace,rep))
                    assert sum(counts.values())==totals['boundaries']
                    value=mutual_information(counts)
                    row={'model':model,'seed':seed,'representation':representation,'replicate':rep,'mi_bits':value}
                    json_line(cf,{**row,'counts':count_rows(counts)})
                    if rep==-1:raw=value;cells=len(counts)
                    else:values.append(value);replicates.append(row)
                summaries.append({'model':model,'seed':seed,'representation':representation,**totals,'raw_occupied_cells':cells,**summarize(raw,values)})
    csv_write(out/'permutation_statistics.csv',replicates);csv_write(out/'summary.csv',summaries)
    observed={s['representation']:s for s in summaries if s['model']=='observed'}
    contrasts=[{'model':s['model'],'seed':s['seed'],'representation':s['representation'],
      'observed_minus_generated_corrected_bits':observed[s['representation']]['corrected_mi_bits']-s['corrected_mi_bits']} for s in summaries if s['model']!='observed']
    csv_write(out/'contrasts.csv',contrasts)
    result={'view':name,'namespace':namespace,'split':'train_development_only','denominators':totals,'summary':summaries,'contrasts':contrasts,
      'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}}
    dump(out/'results.json',result);return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E010/v1');args=ap.parse_args();out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs in project')
    if out.exists():raise FileExistsError('Preserve prior/partial outputs')
    start=time.perf_counter();check_priors();views=get_views();folds=load('data/metadata/E005_development_folds.json')['folds']
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
      'experiments/E010_edges_protocol_v1.md','src/statistics/edge_coupling.py','tests/test_edge_coupling.py','tools/run_edge_coupling.py',
      'src/statistics/development_models.py','src/statistics/matched_controls.py','src/statistics/spacing.py',
      'tools/run_development_models.py','src/corpus/atomic_units.py','results/E009/report_artifact_manifest.json']
    paths+=['data/raw/E008_sources/'+s for s in RULES.values()]
    paths+=[generated_path(e,n) for n in views for e,_,_ in SPECS]
    out.mkdir(parents=True);provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
      'command':'python tools/run_edge_coupling.py --output '+args.output,'hashes':{p:sha(p) for p in paths},
      'main_holdout_used':False,'permutations':REPS,'permutation_namespace':'E010-right-edge-v1','saved_generation_specs':SPECS}
    dump(out/'provenance.json',provenance);result={'status':'running','provenance':provenance,'views':{}}
    try:
        for name,records in sorted(views.items()):
            vv=out/name.replace('|','_');r=run_view(name,records,folds,vv)
            result['views'][name]={'result_path':(vv/'results.json').relative_to(ROOT).as_posix(),'sha256':sha(vv/'results.json'),
              'summary':r['summary'],'contrasts':r['contrasts']}
            dump(out/'progress.json',result);print('Completed '+name,flush=True)
        result['status']='complete';result['elapsed_seconds']=time.perf_counter()-start;dump(out/'results.json',result)
        print('Complete: '+str(round(result['elapsed_seconds'],2))+' seconds',flush=True)
    except Exception:
        dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
