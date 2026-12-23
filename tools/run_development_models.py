"""Run frozen E005: development-fold scores plus out-of-fold template generations."""
import argparse,csv,gzip,hashlib,json,math,platform,sys,time
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.statistics.development_models import CharacterModels,MODELS,partition,seeded
from src.statistics.matched_controls import training_views,fingerprint,WindowPool,token_lines,occurrence_pools,sample_prepared,quantile

SEEDS=[20261001,20261002,20261003]
CONTRASTS=[('U','P'),('U','M1'),('M1','M2'),('M1','M1P'),('M2','M1P')]
def load(p):return json.loads((ROOT/p).read_text('utf-8-sig'))
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
def dump(p,value):p.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def csv_write(path,rows):
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
def json_line(handle,value):handle.write(json.dumps(value,separators=(',',':'))+'\n')
def check_priors():
    for result in ['results/E002_training_baselines.json','results/E003/v1/results.json','results/E004a/v1/results.json','results/E004b/v1/results.json']:
        for p,h in load(result)['provenance']['hashes'].items():assert sha(p)==h,p
    for p,h in load('results/E004b/report_artifact_manifest.json')['hashes'].items():assert sha(p)==h,p
    assert sha('results/E004b/v1/results.json')==load('results/E004b/v1/validation.json')['result_sha256']
def get_views():
    rows=[]
    with (ROOT/'data/processed/loci.jsonl').open(encoding='utf-8') as f:
        for line in f:
            row=json.loads(line)
            if row['split']=='train' and row['source_id'] in ['ZL','IT']:rows.append(row)
    index={(r['source_id'],r['locus_id']):r for r in rows};views,_=training_views(rows)
    return {name:[{'locus_id':key,'folio_group':index[name.split('|')[0],key]['folio_group'],'split':'train','tokens':tokens} for key,tokens in items] for name,items in sorted(views.items())}
def metric_samples(segments):
    namespace=fingerprint(segments);wp=WindowPool(segments);lines=token_lines(segments)
    pools=occurrence_pools(lines);tokens=[t for line in lines for t in line]
    rows=[]
    for rep in range(32):rows.extend({'replicate':rep,**s} for s in sample_prepared(wp,pools,tokens,namespace,rep))
    groups=defaultdict(list)
    for row in rows:groups[row['panel'],row['budget']].append(row)
    summary=[]
    for (panel,budget),samples in groups.items():
        metrics={}
        for key in samples[0]:
            if key in ['replicate','panel','budget']:continue
            values=[r[key] for r in samples]
            metrics[key]={'mean':math.fsum(values)/32,'resampling_2.5_97.5':[quantile(values,.025),quantile(values,.975)]}
        summary.append({'panel':panel,'budget':budget,'replicates':32,'metrics':metrics})
    return summary,rows

def run_view(name,records,folds,out):
    out.mkdir();namespace=fingerprint([r['tokens'] for r in records])
    score_rows=[];fold_rows=[];generation_records={(kind,seed):{} for kind in (*MODELS,'LEX') for seed in SEEDS}
    generation_novelty=defaultdict(CounterLike);observed_novelty=CounterLike()
    prediction_fields=['model','fold','folio_group','locus_id','token_index','token','length','nll_bits','novel_to_fit','observed_character_probabilities']
    with gzip.open(out/'token_predictions.csv.gz','wt',encoding='utf-8',newline='',compresslevel=3) as pf, gzip.open(out/'fit_counts.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as ff, gzip.open(out/'generated_loci.jsonl.gz','wt',encoding='utf-8',compresslevel=3) as gf:
        writer=csv.DictWriter(pf,fieldnames=prediction_fields);writer.writeheader()
        for fold in range(5):
            fit,evaluation=partition(records,folds,fold);tokens=[t for r in fit for t in r['tokens']]
            models=CharacterModels(tokens);snapshot=models.snapshot()
            snapshot.update({'fold':fold,'fit_groups':sorted({r['folio_group'] for r in fit}),
               'evaluation_groups':sorted({r['folio_group'] for r in evaluation}),
               'fit_locus_ids':[r['locus_id'] for r in fit],'evaluation_locus_ids':[r['locus_id'] for r in evaluation]})
            json_line(ff,snapshot)
            rngs={(kind,seed):seeded('E005-generate-v1',namespace,fold,kind,seed) for kind,seed in generation_records}
            aggregate={model:defaultdict(lambda:[0.0,0,0]) for model in MODELS}
            for row in evaluation:
                group=row['folio_group'];locus=row['locus_id']
                for i,token in enumerate(row['tokens']):
                    novel=token not in models.vocabulary;observed_novelty.add(novel,False)
                    for model in MODELS:
                        loss,probabilities=models.score(token,model)
                        writer.writerow({'model':model,'fold':fold,'folio_group':group,'locus_id':locus,'token_index':i,
                           'token':token,'length':len(token),'nll_bits':loss,'novel_to_fit':int(novel),
                           'observed_character_probabilities':json.dumps(probabilities,separators=(',',':'))})
                        a=aggregate[model][group];a[0]+=loss;a[1]+=len(token);a[2]+=1
                for (kind,seed),rng in rngs.items():
                    generated=[];novels=[];fallbacks=[]
                    for token in row['tokens']:
                        if kind=='LEX':word,fallback=models.lexical(len(token),rng)
                        else:word=models.generate(len(token),kind,rng);fallback=False
                        assert len(word)==len(token)
                        novel=word not in models.vocabulary
                        generated.append(word);novels.append(novel);fallbacks.append(fallback)
                        generation_novelty[kind,seed].add(novel,fallback)
                    generation_records[kind,seed][locus]=' '.join(generated)
                    json_line(gf,{'fold':fold,'folio_group':group,'locus_id':locus,'model':kind,'seed':seed,
                       'tokens':generated,'original_lengths':list(map(len,row['tokens'])),'novel_to_fit':novels,'lexical_fallback':fallbacks})
            for model,groups in aggregate.items():
                for group,(bits,chars,count) in groups.items():score_rows.append({'model':model,'fold':fold,'folio_group':group,'nll_bits':bits,'characters':chars,'tokens':count,'bits_per_character':bits/chars})
                fold_rows.append({'model':model,'fold':fold,'fit_groups':len(snapshot['fit_groups']),'evaluation_groups':len(groups),
                  'fit_tokens':len(tokens),'fit_characters':sum(map(len,tokens)),'fit_vocabulary':len(models.vocabulary),
                  'evaluation_characters':sum(x[1] for x in groups.values()),
                  'character_weighted_bits':sum(x[0] for x in groups.values())/sum(x[1] for x in groups.values()),
                  'folio_weighted_bits':math.fsum(x[0]/x[1] for x in groups.values())/len(groups),**models.complexity(model)})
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
        rng=seeded('E005-bootstrap-v1',namespace,base,candidate)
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
    files=[p for p in out.iterdir() if p.is_file()]
    result={'view':name,'split':'train_development_only','view_fingerprint':namespace,'prediction':predictions,'paired_contrasts':contrasts,
      'generation_diagnostics':diagnostics,'artifacts':{p.name:sha(p.relative_to(ROOT)) for p in files}}
    dump(out/'results.json',result)
    return result

class CounterLike:
    def __init__(self):self.n=0;self.novel=0;self.fallback=0
    def add(self,novel,fallback):self.n+=1;self.novel+=int(novel);self.fallback+=int(fallback)
    def summary(self):return {'tokens':self.n,'novel_tokens':self.novel,'novel_fraction':self.novel/self.n,'lexical_fallback_tokens':self.fallback}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='results/E005/v1');args=ap.parse_args()
    out=(ROOT/args.output).resolve()
    if not out.is_relative_to(ROOT):raise ValueError('Keep outputs inside project')
    if out.exists() and any(out.iterdir()):raise FileExistsError('Prior/partial results must not be overwritten')
    start=time.perf_counter();check_priors();views=get_views();foldmeta=load('data/metadata/E005_development_folds.json');folds=foldmeta['folds']
    assert sha('data/metadata/folio_split.json')==foldmeta['base_split_sha256']
    paths=['data/processed/loci.jsonl','data/metadata/folio_split.json','data/metadata/E005_development_folds.json',
      'experiments/E005_prediction_protocol_v1.md','src/statistics/development_models.py','src/statistics/matched_controls.py',
      'src/statistics/spacing.py','src/statistics/character_entropy.py','tools/run_development_models.py','tests/test_development_models.py',
      'results/E004b/v1/results.json','results/E004b/report_artifact_manifest.json']
    provenance={'created_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'command':f'python tools/run_development_models.py --output {args.output}',
       'hashes':{p:sha(p) for p in paths},'generation_seeds':SEEDS,'sampling_replicates':32,'main_holdout_used':False}
    out.mkdir(parents=True);dump(out/'provenance.json',provenance);completed={}
    for name,records in views.items():
        assert len(records)==sum(s['loci'] for s in foldmeta['support'][name].values())
        dirname=name.replace('|','_');result=run_view(name,records,folds,out/dirname)
        completed[name]={'result_path':(out/dirname/'results.json').relative_to(ROOT).as_posix(),'sha256':sha((out/dirname/'results.json').relative_to(ROOT)),
          'prediction':result['prediction'],'paired_contrasts':result['paired_contrasts']}
        dump(out/'progress.json',{'completed_views':list(completed),'total_views':6,'elapsed_seconds':time.perf_counter()-start})
        print(f'Completed {len(completed)}/6: {name}',flush=True)
        if time.perf_counter()-start>600 and len(completed)<6:raise RuntimeError('Ten-minute cap reached; completed-view checkpoints preserved')
    dump(out/'results.json',{'status':'complete','provenance':provenance,'views':completed,'elapsed_seconds':time.perf_counter()-start,
      'limits':['Development folds are within previously explored train, not main validation/test.',
       'All scores and generation condition on observed token lengths and boundaries.',
       'Ranges resample fixed scores/realizations; no model refitting or population confidence claim.',
       'No source language, translation or historical mechanism established.']})
    print(json.dumps({'status':'complete','elapsed_seconds':time.perf_counter()-start,'views':len(completed)}))

if __name__=='__main__':main()
