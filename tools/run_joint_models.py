"""Run frozen E006 using preserved E005 data and metric helpers."""
import argparse,gzip,csv,json,math,platform,sys,time
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.joint_models import JointModels,MODELS
from src.statistics.development_models import partition,seeded
from src.statistics.matched_controls import fingerprint,quantile
from tools.run_development_models import get_views,metric_samples,load,sha,dump,csv_write,json_line,check_priors as check_older
SEEDS=[20261011,20261012,20261013]
CONTRASTS=[('M1P','M2P'),('M1P','M1P_LEX'),('M2P','M2P_LEX'),('M1P_LEX','M2P_LEX')]

def check_priors():
    check_older()
    root=load('results/E005/v1/results.json')
    for p,h in root['provenance']['hashes'].items():assert sha(p)==h,p
    for v in root['views'].values():
        assert sha(v['result_path'])==v['sha256']
        directory=Path(v['result_path']).parent
        for p,h in load(v['result_path'])['artifacts'].items():assert sha(directory/p)==h,p
    for p,h in load('results/E005/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p

def run_view(name,records,folds,out):
    out.mkdir();namespace=fingerprint([r['tokens'] for r in records])
    subgroups=defaultdict(lambda:[0.,0,0]);score_rows=[];fold_rows=[];generation_records={(kind,seed):{} for kind in (*MODELS,'LEX') for seed in SEEDS}
    generation_novelty=defaultdict(CounterLike);observed_novelty=CounterLike()
    prediction_fields=['model','fold','folio_group','locus_id','token_index','token','length','nll_bits','novel_to_fit','probability_components']
    with gzip.open(out/'token_predictions.csv.gz','wt',encoding='utf-8',newline='',compresslevel=3) as pf, gzip.open(out/'fit_counts.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as ff, gzip.open(out/'generated_loci.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as gf:
        writer=csv.DictWriter(pf,fieldnames=prediction_fields);writer.writeheader()
        for fold in range(5):
            fit,evaluation=partition(records,folds,fold);tokens=[t for r in fit for t in r['tokens']]
            models=JointModels(tokens);snapshot=models.snapshot()
            snapshot.update({'fold':fold,'fit_groups':sorted({r['folio_group'] for r in fit}),
               'evaluation_groups':sorted({r['folio_group'] for r in evaluation}),
               'fit_locus_ids':[r['locus_id'] for r in fit],'evaluation_locus_ids':[r['locus_id'] for r in evaluation]})
            json_line(ff,snapshot)
            rngs={(kind,seed):seeded('E006-generate-v1',namespace,fold,kind,seed) for kind,seed in generation_records}
            aggregate={model:defaultdict(lambda:[0.0,0,0]) for model in MODELS}
            for row in evaluation:
                group=row['folio_group'];locus=row['locus_id']
                for i,token in enumerate(row['tokens']):
                    novel=token not in models.vocabulary;observed_novelty.add(novel,False)
                    for model in MODELS:
                        loss,probabilities=models.score(token,model)
                        category="missing_length" if probabilities["missing_fitting_length"] else ("novel" if novel else "known")
                        sg=subgroups[model,category];sg[0]+=loss;sg[1]+=len(token);sg[2]+=1
                        writer.writerow({'model':model,'fold':fold,'folio_group':group,'locus_id':locus,'token_index':i,
                           'token':token,'length':len(token),'nll_bits':loss,'novel_to_fit':int(novel),
                           'probability_components':json.dumps(probabilities,separators=(',',':'))})
                        a=aggregate[model][group];a[0]+=loss;a[1]+=len(token);a[2]+=1
                for (kind,seed),rng in rngs.items():
                    generated=[];novels=[];fallbacks=[];branches=[]
                    for token in row['tokens']:
                        word,fallback,branch=models.draw(len(token),kind,rng)
                        assert len(word)==len(token)
                        novel=word not in models.vocabulary
                        generated.append(word);novels.append(novel);fallbacks.append(fallback);branches.append(branch)
                        generation_novelty[kind,seed].add(novel,fallback)
                    generation_records[kind,seed][locus]=' '.join(generated)
                    json_line(gf,{'fold':fold,'folio_group':group,'locus_id':locus,'model':kind,'seed':seed,
                       'tokens':generated,'original_lengths':list(map(len,row['tokens'])),'novel_to_fit':novels,'lexical_fallback':fallbacks,'branches':branches})
            for model,groups in aggregate.items():
                for group,(bits,chars,count) in groups.items():score_rows.append({'model':model,'fold':fold,'folio_group':group,'nll_bits':bits,'characters':chars,'tokens':count,'bits_per_character':bits/chars})
                fold_rows.append({'model':model,'fold':fold,'fit_groups':len(snapshot['fit_groups']),'evaluation_groups':len(groups),
                  'fit_tokens':len(tokens),'fit_characters':sum(map(len,tokens)),'fit_vocabulary':len(models.vocabulary),
                  'evaluation_characters':sum(x[1] for x in groups.values()),
                  'character_weighted_bits':sum(x[0] for x in groups.values())/sum(x[1] for x in groups.values()),
                  'folio_weighted_bits':math.fsum(x[0]/x[1] for x in groups.values())/len(groups),**models.complexity(model)})
    subgroup_rows=[{'model':m,'category':c,'nll_bits':a[0],'characters':a[1],'tokens':a[2],'bits_per_character':a[0]/a[1]} for (m,c),a in sorted(subgroups.items())]
    csv_write(out/'subgroup_scores.csv',subgroup_rows)
    csv_write(out/'folio_scores.csv',score_rows);csv_write(out/'fold_scores.csv',fold_rows)
    predictions={}
    for model in MODELS:
        selected=[r for r in score_rows if r['model']==model]
        predictions[model]={'folio_groups':len(selected),'characters':sum(r['characters'] for r in selected),'tokens':sum(r['tokens'] for r in selected),
          'character_weighted_bits':sum(r['nll_bits'] for r in selected)/sum(r['characters'] for r in selected),
          'folio_weighted_bits':math.fsum(r['bits_per_character'] for r in selected)/len(selected)}
    index={(r['model'],r['folio_group']):r for r in score_rows};groups=sorted({r['folio_group'] for r in records});contrasts=[];deltas=[]
    for base,candidate in CONTRASTS:
        values=[index[base,g]['bits_per_character']-index[candidate,g]['bits_per_character'] for g in groups]
        rng=seeded('E006-bootstrap-v1',namespace,base,candidate)
        draws=[math.fsum(rng.choice(values) for _ in values)/len(values) for __ in range(2000)]
        contrasts.append({'baseline':base,'candidate':candidate,'mean_folio_improvement_bits':math.fsum(values)/len(values),
          'fixed_score_folio_resampling_2.5_97.5':[quantile(draws,.025),quantile(draws,.975)],'folio_groups':len(groups),'replicates':2000})
        deltas.extend({'baseline':base,'candidate':candidate,'folio_group':g,'improvement_bits':v} for g,v in zip(groups,values))
    csv_write(out/'paired_folio_differences.csv',deltas)
    obs,rows=metric_samples([' '.join(r['tokens']) for r in records]);all_metrics=[{'construction':'observed','seed':'',**r} for r in rows]
    diagnostics={'observed':{'novelty':observed_novelty.summary(),'metrics':obs}}
    for (kind,seed),loci in generation_records.items():
        assert set(loci)=={r['locus_id'] for r in records}
        stats,rows=metric_samples([loci[r['locus_id']] for r in records])
        diagnostics[f'{kind}|{seed}']={'novelty':generation_novelty[kind,seed].summary(),'metrics':stats}
        all_metrics.extend({'construction':kind,'seed':seed,**r} for r in rows)
    csv_write(out/'generation_metric_samples.csv',all_metrics)
    prior=load('results/E005/v1/'+name.replace('|','_')+'/results.json')
    assert predictions['M1P']==prior['prediction']['M1P'],'E005 baseline changed'
    assert diagnostics['observed']==prior['generation_diagnostics']['observed'],'Observed diagnostics changed'
    files=[p for p in out.iterdir() if p.is_file()]
    result={'view':name,'split':'train_development_only','view_fingerprint':namespace,'prediction':predictions,'paired_contrasts':contrasts,
      'subgroup_scores':subgroup_rows,'generation_diagnostics':diagnostics,'artifacts':{p.name:sha(p.relative_to(ROOT)) for p in files}}
    dump(out/'results.json',result)
    return result

class CounterLike:
    def __init__(self):self.n=0;self.novel=0;self.fallback=0
    def add(self,novel,fallback):self.n+=1;self.novel+=int(novel);self.fallback+=int(fallback)
    def summary(self):return {'tokens':self.n,'novel_tokens':self.novel,'novel_fraction':self.novel/self.n,'lexical_fallback_tokens':self.fallback}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E006/v1');args=ap.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Outputs must stay in project')
    if out.exists():raise FileExistsError('Use a new output directory; preserve prior/partial runs')
    start=time.perf_counter();check_priors();views=get_views();foldmeta=load('data/metadata/E005_development_folds.json');folds=foldmeta['folds']
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
      'experiments/E006_joint_models_protocol_v1.md','src/statistics/joint_models.py','tests/test_joint_models.py',
      'src/statistics/development_models.py','src/statistics/matched_controls.py','src/statistics/spacing.py','src/statistics/character_entropy.py',
      'tools/run_joint_models.py','tools/run_development_models.py','results/E005/v1/results.json','results/E005/report_artifact_manifest.json']
    provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
      'command':f'python tools/run_joint_models.py --output {args.output}',
      'hashes':{p:sha(p) for p in paths},'generation_seeds':SEEDS,'sampling_replicates':32,'main_holdout_used':False}
    out.mkdir(parents=True);dump(out/'provenance.json',provenance);completed={}
    for name,records in views.items():
        assert len(records)==sum(s['loci'] for s in foldmeta['support'][name].values())
        directory=out/name.replace('|','_');r=run_view(name,records,folds,directory)
        completed[name]={'result_path':(directory/'results.json').relative_to(ROOT).as_posix(),'sha256':sha((directory/'results.json').relative_to(ROOT)),
          'prediction':r['prediction'],'paired_contrasts':r['paired_contrasts']}
        dump(out/'progress.json',{'completed_views':list(completed),'total_views':6,'elapsed_seconds':time.perf_counter()-start})
        print(f'Completed {len(completed)}/6: {name}',flush=True)
        if time.perf_counter()-start>600 and len(completed)<6:raise RuntimeError('Ten-minute budget exceeded; checkpoints preserved')
    dump(out/'results.json',{'status':'complete','provenance':provenance,'views':completed,'elapsed_seconds':time.perf_counter()-start,
      'limits':['Adaptive development within main train; no validation/test inference.',
        'External token lengths and boundaries supplied; no natural stopping model.',
        'Mixture weight is a fixed model setting, not a historical copying rate.',
        'Fixed-score resampling omits refitting uncertainty; no population confidence claim.',
        'No semantics, decipherment or historical mechanism established.']})
    print(json.dumps({'status':'complete','elapsed_seconds':time.perf_counter()-start,'views':len(completed)}))
if __name__=='__main__':main()
