"""Execute the frozen E011 first-character prediction and generation round."""
import argparse,gzip,json,math,platform,sys,time,traceback
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.boundary_models import BoundaryModels,KINDS,CANDIDATES
from src.statistics.edge_coupling import edges,joint_counts,mutual_information,summarize,count_rows
from src.statistics.development_models import partition,seeded
from src.statistics.matched_controls import fingerprint,quantile
from src.corpus.atomic_units import UnitMap
from tools.run_development_models import load,sha,dump,csv_write,json_line,get_views,metric_samples
from tools.run_edge_coupling import check_priors as older
from tools.run_unit_audit import RULES
SEEDS=[20261031,20261032,20261033]
CONTRASTS=[('M2P','CTX'),('CTX','EDGE_EVA'),('CTX','EDGE_STA'),('EDGE_EVA','EDGE_STA')]

def check_priors():
    older();r=load('results/E010/v1/results.json')
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    for v in r['views'].values():
        assert sha(v['result_path'])==v['sha256'];d=load(v['result_path'])
        for p,h in d['artifacts'].items():assert sha(Path(v['result_path']).parent/p)==h,p
    for p,h in load('results/E010/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def edge_diagnostics(name,records,pools,mapper,out):
    namespace=fingerprint([r['tokens'] for r in records]);summaries=[];replicates=[];cache={}
    class CachedMap:
        def encode(self,word):
            if word not in cache:cache[word]=mapper.encode(word)[0]
            return cache[word],None
    reference=load('results/E010/v1/'+name.replace('|','_')+'/results.json')
    obs={x['representation']:x['corrected_mi_bits'] for x in reference['summary'] if x['model']=='observed'}
    with gzip.open(out/'edge_joint_counts.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as cf:
        for (kind,seed),pool in pools.items():
            for rep in ['EVA','STA']:
                lines=[edges(pool[r['locus_id']],None if rep=='EVA' else CachedMap()) for r in records];values=[]
                for replicate in [-1,*range(100)]:
                    counts=joint_counts(lines,None if replicate==-1 else seeded('E010-right-edge-v1',namespace,replicate));value=mutual_information(counts)
                    meta={'model':kind,'seed':seed,'representation':rep,'replicate':replicate,'mi_bits':value}
                    json_line(cf,{**meta,'counts':count_rows(counts)})
                    if replicate==-1:raw=value;cells=len(counts)
                    else:values.append(value);replicates.append(meta)
                ss=summarize(raw,values)
                summaries.append({'model':kind,'seed':seed,'representation':rep,'boundaries':sum(len(r['tokens'])-1 for r in records),
                  'raw_occupied_cells':cells,**ss,'observed_minus_generated_corrected_bits':obs[rep]-ss['corrected_mi_bits']})
    csv_write(out/'edge_summary.csv',summaries);csv_write(out/'edge_permutation_statistics.csv',replicates)
    return summaries

def run_view(name,records,folds,out):
    out.mkdir();namespace=fingerprint([r['tokens'] for r in records]);mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/RULES[name.split('|')[0]])
    pools={(k,s):{} for k in CANDIDATES for s in SEEDS};novelty=defaultdict(lambda:[0,0]);support=defaultdict(lambda:[0,0,0]);folio=[];capacity=[]
    with gzip.open(out/'fit_counts.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as ff,gzip.open(out/'token_predictions.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as pf,gzip.open(out/'generated_loci.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as gf:
        for fold in range(5):
            fit,evaluation=partition(records,folds,fold);model=BoundaryModels([r['tokens'] for r in fit],mapper)
            snapshot=model.snapshot();snapshot.update({'fold':fold,'fit_groups':sorted({r['folio_group'] for r in fit}),
              'evaluation_groups':sorted({r['folio_group'] for r in evaluation}),'fit_locus_ids':[r['locus_id'] for r in fit],'evaluation_locus_ids':[r['locus_id'] for r in evaluation]})
            json_line(ff,snapshot);sums=defaultdict(lambda:[0.,0,0,0.,0]);rngs={(k,s):seeded('E011-generate-v1',namespace,fold,k,s) for k,s in pools}
            for row in evaluation:
                group,locus,words=row['folio_group'],row['locus_id'],row['tokens']
                for j,word in enumerate(words):
                    previous=words[j-1] if j else None
                    for kind in KINDS:
                        bits,detail=model.score(word,kind,previous,j,len(words));a=sums[kind,group];a[0]+=bits;a[1]+=len(word);a[2]+=1
                        if j:
                            a[3]+=detail['first_nll_bits'];a[4]+=1
                            if kind!='M2P':
                                s=support[kind];s[0]+=1;s[1]+=detail['count']==0;s[2]+=detail['context_control_count']==0
                        json_line(pf,{'model':kind,'fold':fold,'folio_group':group,'locus_id':locus,'token_index':j,'token':word,
                          'length':len(word),'previous_token':previous,'nll_bits':bits,'detail':detail})
                for (kind,seed),rng in rngs.items():
                    generated=[];novels=[]
                    for j,word in enumerate(words):
                        token=model.generate(len(word),kind,generated[-1] if generated else None,j,len(words),rng);generated.append(token)
                        novel=token not in model.base.vocabulary;novels.append(novel);a=novelty[kind,seed];a[0]+=1;a[1]+=novel
                    pools[kind,seed][locus]=generated
                    json_line(gf,{'model':kind,'seed':seed,'fold':fold,'folio_group':group,'locus_id':locus,'tokens':generated,
                      'original_lengths':list(map(len,words)),'novel_to_fit':novels})
            for (kind,group),(bits,chars,tokens,firstbits,boundaries) in sums.items():
                folio.append({'model':kind,'fold':fold,'folio_group':group,'nll_bits':bits,'characters':chars,'tokens':tokens,'first_nll_bits':firstbits,
                  'boundaries':boundaries,'bits_per_character':bits/chars,'bits_per_boundary':firstbits/boundaries})
            for kind in KINDS:capacity.append({'model':kind,'fold':fold,**model.complexity(kind)})
            del model
    csv_write(out/'folio_scores.csv',folio);csv_write(out/'capacity.csv',capacity);prediction={}
    for kind in KINDS:
        rows=[r for r in folio if r['model']==kind]
        prediction[kind]={'folio_groups':len(rows),'characters':sum(x['characters'] for x in rows),'tokens':sum(x['tokens'] for x in rows),
          'boundaries':sum(x['boundaries'] for x in rows),'folio_weighted_bits':math.fsum(x['bits_per_character'] for x in rows)/len(rows),
          'character_weighted_bits':math.fsum(x['nll_bits'] for x in rows)/sum(x['characters'] for x in rows),
          'folio_weighted_boundary_bits':math.fsum(x['bits_per_boundary'] for x in rows)/len(rows),
          'boundary_weighted_bits':math.fsum(x['first_nll_bits'] for x in rows)/sum(x['boundaries'] for x in rows)}
    prior=load('results/E006/v1/'+name.replace('|','_')+'/results.json')
    for key,value in prior['prediction']['M2P'].items():assert math.isclose(prediction['M2P'][key],value,abs_tol=2e-10,rel_tol=1e-11),(key,value)
    groups=sorted({r['folio_group'] for r in records});idx={(r['model'],r['folio_group']):r for r in folio};contrasts=[];deltas=[]
    for base,candidate in CONTRASTS:
        values={endpoint:[idx[base,g][endpoint]-idx[candidate,g][endpoint] for g in groups] for endpoint in ['bits_per_boundary','bits_per_character']}
        rng=seeded('E011-bootstrap-v1',namespace,base,candidate);indices=[[rng.randrange(len(groups)) for _ in groups] for _ in range(2000)]
        for endpoint,vs in values.items():
            draws=[math.fsum(vs[i] for i in draw)/len(groups) for draw in indices]
            contrasts.append({'baseline':base,'candidate':candidate,'endpoint':endpoint,'mean_folio_improvement_bits':math.fsum(vs)/len(vs),
              'fixed_score_folio_resampling_2.5_97.5':[quantile(draws,.025),quantile(draws,.975)],'replicates':2000,'folio_groups':len(groups)})
            deltas.extend({'baseline':base,'candidate':candidate,'endpoint':endpoint,'folio_group':g,'improvement_bits':v} for g,v in zip(groups,vs))
    csv_write(out/'paired_folio_differences.csv',deltas);metrics=[];diagnostics={}
    for (kind,seed),pool in pools.items():
        stats,rows=metric_samples([' '.join(pool[r['locus_id']]) for r in records]);n,novel=novelty[kind,seed]
        diagnostics[kind+'|'+str(seed)]={'novelty':{'tokens':n,'novel_tokens':novel,'novel_fraction':novel/n},'metrics':stats}
        metrics.extend({'construction':kind,'seed':seed,**r} for r in rows)
    csv_write(out/'generation_metric_samples.csv',metrics);edge=edge_diagnostics(name,records,pools,mapper,out)
    result={'view':name,'namespace':namespace,'split':'train_development_only','prediction':prediction,'paired_contrasts':contrasts,
      'context_support':{k:{'evaluated_boundaries':a[0],'zero_target_context':a[1],'zero_control_context':a[2]} for k,a in support.items()},
      'generation_diagnostics':diagnostics,'edge_diagnostics':edge,
      'reference_diagnostics_path':'results/E006/v1/'+name.replace('|','_')+'/results.json',
      'reference_edge_path':'results/E010/v1/'+name.replace('|','_')+'/results.json',
      'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}}
    dump(out/'results.json',result);return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E011/v1');args=ap.parse_args();out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs inside project')
    if out.exists():raise FileExistsError('Preserve prior/partial runs')
    start=time.perf_counter();check_priors();views=get_views();folds=load('data/metadata/E005_development_folds.json')['folds']
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
      'experiments/E011_boundary_protocol_v1.md','src/statistics/boundary_models.py','tests/test_boundary_models.py','tools/run_boundary_models.py',
      'src/statistics/joint_models.py','src/statistics/development_models.py','src/statistics/matched_controls.py','src/statistics/edge_coupling.py',
      'src/statistics/spacing.py','src/corpus/atomic_units.py','tools/run_development_models.py','results/E010/report_artifact_manifest.json']
    paths+=['data/raw/E008_sources/'+s for s in RULES.values()]
    paths+=['results/'+exp+'/v1/'+n.replace('|','_')+'/results.json' for n in views for exp in ['E006','E010']]
    out.mkdir(parents=True);provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
      'command':'python tools/run_boundary_models.py --output '+args.output,'hashes':{p:sha(p) for p in paths},'main_holdout_used':False,
      'generation_seeds':SEEDS,'resampling_replicates':2000,'edge_permutations':100}
    dump(out/'provenance.json',provenance);result={'status':'running','provenance':provenance,'views':{}}
    try:
        for name,records in sorted(views.items()):
            vv=out/name.replace('|','_');r=run_view(name,records,folds,vv)
            result['views'][name]={'result_path':(vv/'results.json').relative_to(ROOT).as_posix(),'sha256':sha(vv/'results.json'),
              'prediction':r['prediction'],'paired_contrasts':r['paired_contrasts']}
            dump(out/'progress.json',result);print('Completed '+name,flush=True)
        result['status']='complete';result['elapsed_seconds']=time.perf_counter()-start;dump(out/'results.json',result)
        print('Complete: '+str(round(result['elapsed_seconds'],2))+' seconds',flush=True)
    except Exception:
        dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
