"""Run the fixed E009 surface-probability models on train-only development folds."""
import argparse,gzip,json,math,platform,sys,time,traceback
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.corpus.atomic_units import UnitMap
from src.statistics.surface_models import SurfaceModels,KINDS
from src.statistics.joint_models import JointModels
from src.statistics.development_models import partition,seeded,ALPHABET
from src.statistics.matched_controls import fingerprint,quantile
from tools.run_development_models import load,sha,dump,csv_write,json_line,get_views,metric_samples
from tools.run_unit_audit import check_priors as older,RULES
SEEDS=[20261021,20261022,20261023]
CONTRASTS=[('M2P','SU'),('M2P','S1P'),('SU','S1P')]
def check_priors():
    older();r=load('results/E008/v1/results.json')
    for p,h in r['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in r['artifacts'].items():assert sha('results/E008/v1/'+p)==h,p
    for p,h in load('results/E008/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def run_view(name,records,folds,out):
    out.mkdir();source=name.split('|')[0];mapper=UnitMap.read(ROOT/'data/raw/E008_sources'/RULES[source])
    namespace=fingerprint([r['tokens'] for r in records]);folio=[];fold_rows=[]
    generated={(kind,seed):{} for kind in KINDS for seed in SEEDS};novelty=defaultdict(lambda:[0,0,0]);preimages=defaultdict(lambda:[0,0,0.])
    with gzip.open(out/'fit_counts.jsonl.gz','wt',encoding='utf-8') as fitf,gzip.open(out/'token_predictions.jsonl.gz','wt',encoding='utf-8') as pf,gzip.open(out/'generated_loci.jsonl.gz','wt',encoding='utf-8') as gf:
        for fold in range(5):
            fit,evaluation=partition(records,folds,fold);tokens=[t for r in fit for t in r['tokens']]
            model=SurfaceModels(tokens,mapper);baseline=JointModels(tokens);assert model.alphabet==set(ALPHABET)
            snapshot=model.snapshot();snapshot.update({'fold':fold,'fit_groups':sorted({r['folio_group'] for r in fit}),
              'evaluation_groups':sorted({r['folio_group'] for r in evaluation}),'fit_locus_ids':[r['locus_id'] for r in fit],
              'evaluation_locus_ids':[r['locus_id'] for r in evaluation],'baseline_snapshot':baseline.snapshot()})
            json_line(fitf,snapshot);sums=defaultdict(lambda:[0.,0,0]);rngs={(k,s):seeded('E009-generate-v1',namespace,fold,k,s) for k,s in generated}
            canonical_cache={}
            for row in evaluation:
                group=row['folio_group'];locus=row['locus_id']
                for index,token in enumerate(row['tokens']):
                    for kind in ['M2P',*KINDS]:
                        if kind=='M2P':loss,detail=baseline.score(token,'M2P')
                        else:
                            loss,detail=model.score(token,kind);a=preimages[kind];a[0]+=1;a[1]+=detail['preimage_count']>1;a[2]+=detail['canonical_preimage_share']
                        a=sums[kind,group];a[0]+=loss;a[1]+=len(token);a[2]+=1
                        json_line(pf,{'model':kind,'fold':fold,'folio_group':group,'locus_id':locus,'token_index':index,'token':token,
                          'length':len(token),'nll_bits':loss,'novel_to_fit':token not in model.vocabulary,'detail':detail})
                for (kind,seed),rng in rngs.items():
                    words=[];latent=[];novels=[];canonical=[]
                    for token in row['tokens']:
                        word,units=model.generate(len(token),kind,rng);words.append(word);latent.append(units)
                        novel=word not in model.vocabulary;novels.append(novel)
                        if word not in canonical_cache:canonical_cache[word]=mapper.encode(word)[0]
                        iscanonical=units==canonical_cache[word];canonical.append(iscanonical)
                        a=novelty[kind,seed];a[0]+=1;a[1]+=novel;a[2]+=not iscanonical
                    generated[kind,seed][locus]=' '.join(words)
                    json_line(gf,{'model':kind,'seed':seed,'fold':fold,'folio_group':group,'locus_id':locus,
                      'tokens':words,'latent_units':latent,'original_lengths':list(map(len,row['tokens'])),
                      'novel_to_fit':novels,'canonical_latent':canonical})
            for (kind,group),(bits,chars,count) in sums.items():
                folio.append({'model':kind,'fold':fold,'folio_group':group,'nll_bits':bits,'characters':chars,'tokens':count,'bits_per_character':bits/chars})
            for kind in ['M2P',*KINDS]:
                ss=[v for (k,g),v in sums.items() if k==kind]
                fold_rows.append({'model':kind,'fold':fold,'fit_tokens':len(tokens),'fit_characters':sum(map(len,tokens)),
                  'fit_groups':len(snapshot['fit_groups']),'evaluation_groups':len(snapshot['evaluation_groups']),
                  'evaluation_characters':sum(x[1] for x in ss),'folio_weighted_bits':math.fsum(x[0]/x[1] for x in ss)/len(ss),
                  'character_weighted_bits':math.fsum(x[0] for x in ss)/sum(x[1] for x in ss),
                  **(baseline.complexity(kind) if kind=='M2P' else model.complexity(kind))})
            # Free per-fold dynamic-program and generation caches before the next fit.
            del model,baseline
    csv_write(out/'folio_scores.csv',folio);csv_write(out/'fold_scores.csv',fold_rows)
    predictions={}
    for kind in ['M2P',*KINDS]:
        xx=[x for x in folio if x['model']==kind]
        predictions[kind]={'folio_groups':len(xx),'characters':sum(x['characters'] for x in xx),'tokens':sum(x['tokens'] for x in xx),
          'folio_weighted_bits':math.fsum(x['bits_per_character'] for x in xx)/len(xx),
          'character_weighted_bits':math.fsum(x['nll_bits'] for x in xx)/sum(x['characters'] for x in xx)}
    prior=load('results/E006/v1/'+name.replace('|','_')+'/results.json')
    for key,value in predictions['M2P'].items():assert math.isclose(value,prior['prediction']['M2P'][key],rel_tol=0,abs_tol=1e-12),(key,value)
    groups=sorted({r['folio_group'] for r in records});idx={(r['model'],r['folio_group']):r for r in folio};deltas=[];contrasts=[]
    for base,candidate in CONTRASTS:
        values=[idx[base,g]['bits_per_character']-idx[candidate,g]['bits_per_character'] for g in groups]
        rng=seeded('E009-bootstrap-v1',namespace,base,candidate);draws=[math.fsum(rng.choice(values) for _ in values)/len(values) for _ in range(2000)]
        contrasts.append({'baseline':base,'candidate':candidate,'mean_folio_improvement_bits':math.fsum(values)/len(values),
          'fixed_score_folio_resampling_2.5_97.5':[quantile(draws,.025),quantile(draws,.975)],'folio_groups':len(values),'replicates':2000})
        deltas += [{'baseline':base,'candidate':candidate,'folio_group':g,'improvement_bits':d} for g,d in zip(groups,values)]
    csv_write(out/'paired_folio_differences.csv',deltas)
    metrics=[];diagnostics={}
    for (kind,seed),loci in generated.items():
        stats,rows=metric_samples([loci[r['locus_id']] for r in records]);a=novelty[kind,seed]
        diagnostics[kind+'|'+str(seed)]={'novelty':{'tokens':a[0],'novel_tokens':a[1],'novel_fraction':a[1]/a[0]},
          'latent_paths':{'noncanonical_tokens':a[2],'noncanonical_fraction':a[2]/a[0]},'metrics':stats}
        metrics.extend({'construction':kind,'seed':seed,**r} for r in rows)
    csv_write(out/'generation_metric_samples.csv',metrics)
    result={'view':name,'view_fingerprint':namespace,'split':'train_development_only','prediction':predictions,
      'paired_contrasts':contrasts,'preimage_summary':{k:{'tokens':a[0],'multiple_preimage_tokens':a[1],'mean_canonical_share':a[2]/a[0]} for k,a in preimages.items()},
      'generation_diagnostics':diagnostics,'reference_diagnostics_path':'results/E006/v1/'+name.replace('|','_')+'/results.json',
      'reference_diagnostics_sha256':sha('results/E006/v1/'+name.replace('|','_')+'/results.json'),
      'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file()}}
    dump(out/'results.json',result);return result

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E009/v1');args=ap.parse_args();out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs in project')
    if out.exists():raise FileExistsError('Preserve prior/partial runs')
    start=time.perf_counter();check_priors();views=get_views();folds=load('data/metadata/E005_development_folds.json')['folds']
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
      'data/metadata/E008_documentary_sources.json','experiments/E009_surface_protocol_v1.md','src/statistics/surface_models.py',
      'tests/test_surface_models.py','src/corpus/atomic_units.py','tools/run_surface_models.py','src/statistics/development_models.py',
      'src/statistics/joint_models.py','src/statistics/spacing.py','tools/run_development_models.py','results/E008/report_artifact_manifest.json']
    paths += ['data/raw/E008_sources/'+s for s in RULES.values()]
    out.mkdir(parents=True);provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
      'command':'python tools/run_surface_models.py --output '+args.output,'hashes':{p:sha(p) for p in paths},
      'main_holdout_used':False,'generation_seeds':SEEDS,'resampling_replicates':2000}
    dump(out/'provenance.json',provenance);result={'status':'running','provenance':provenance,'views':{}}
    try:
        for name,records in sorted(views.items()):
            vv=out/name.replace('|','_');r=run_view(name,records,folds,vv)
            result['views'][name]={'result_path':(vv/'results.json').relative_to(ROOT).as_posix(),'sha256':sha(vv/'results.json'),
              'prediction':r['prediction'],'paired_contrasts':r['paired_contrasts']}
            dump(out/'progress.json',result);print('Completed '+name,flush=True)
        result['status']='complete';result['elapsed_seconds']=time.perf_counter()-start;dump(out/'results.json',result)
        print(json.dumps({'seconds':result['elapsed_seconds'],'prediction':{n:r['prediction'] for n,r in result['views'].items()}},indent=2))
    except Exception:
        dump(out/'failure.json',{'status':'failed_stop_interpretation','traceback':traceback.format_exc()});raise
if __name__=='__main__':main()
