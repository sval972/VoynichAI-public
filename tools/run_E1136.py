"""First G/Kgiven cut-only cohorts from frozen CONT/GAP4mask laws."""
import sys,time,json,gzip,random,unittest,platform
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1136_inputs import load,sha,verify,sources,fold_sources,named,MODELS,VIEWS,seed,fixed_totals
from src.statistics.conditional_mask_sampling import BinaryCountBridge,gap_potentials,MaskCensor
from src.statistics.continuous_line import render
from src.statistics.cross_line_collision import cohort,comparison,both_views
BYTES=0
def save(p,b):
    global BYTES
    with (R/p).open('xb') as f:f.write(b)
    if p.startswith('results/E1136/'):BYTES+=len(b)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1136_preregistration.json');verify(reg);assert load('data/metadata/E1136_qualification.json')['feasible']
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_conditional_mask_sampling.py'));assert tests.wasSuccessful()
    paths=['src/statistics/conditional_mask_sampling.py','tools/E1136_inputs.py','tools/E1136_mask_oracle.py','tools/run_E1136.py','tools/audit_E1136.py','tools/qualify_E1136.py','tests/test_conditional_mask_sampling.py','data/metadata/E1136_qualification.json']
    write('data/metadata/E1136_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_conditional_draws=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1136/v1';out.mkdir(parents=True,exist_ok=False);completed=0;checkpoints=0;active=None
    write('results/E1136/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),provided_glyphs_and_word_counts=True,complete_free_generation=False,python=platform.python_version(),newfit=False))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap';assert BYTES<reg['output_cap_bytes'],'128MiBcap'
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1136/v1/{view}';(R/folder).mkdir();rows=sources(view);original=defaultdict(list)
            for r in rows:original[r['group']].append(''.join(render(r['stream'],r['cuts'])))
            observed=cohort(original);assert observed==named(f'results/E1126/v1/{view}/observed.json',load('results/E1126/manifest.json'));write(f'{folder}/observed.json',observed)
            generated={m:[defaultdict(list) for _ in range(39)] for m in MODELS};maxdensity=0.;maxmass=0.
            for fold in range(5):
                snapshot,source=fold_sources(view,fold,rows);prepared={m:[] for m in MODELS}
                for r in source:
                    q=r['provided_word_count']-1;m,t=gap_potentials(r['gap_probabilities']);prepared['GAP4_CUT'].append((r,BinaryCountBridge(m,t,q)));p=r['continuous'];prepared['CONT_CUT'].append((r,BinaryCountBridge(p['potentials'],p['terminal_logs'],q)))
                for mi,model in enumerate(MODELS):
                    ff=f'{folder}/{model}/fold{fold}';(R/ff).mkdir(parents=True)
                    for rep in range(39):
                        rng=random.Random(seed(vi,mi,fold,rep));batch=[];active=dict(configuration=view,model=model,fold=fold,rep=rep,records=batch,provided_glyphs_and_word_counts=True)
                        for r,engine in prepared[model]:
                            active.update(current_source_index=r['source_index'],rng_state_before=rng.getstate());x=engine.sample(rng);line=''.join(render(r['stream'],x['cuts']));k=r['provided_word_count'];assert len(line.split(' '))==k and line.replace(' ','')==''.join(r['stream'])
                            maxdensity=max(maxdensity,x['trace_residual']);maxmass=max(maxmass,x['max_transition_mass_residual']);batch.append(dict(**{key:r[key] for key in ('source_index','locus','page','group','fold','n_gaps','provided_word_count')},provided_glyphs=r['stream'],sampled_cuts=x['cuts'],line=line,conditional_log_probability=x['conditional_log_probability'],trace_residual=x['trace_residual'],max_transition_mass_residual=x['max_transition_mass_residual'],bindings=r['bindings']));generated[model][rep][r['group']].append(line);completed+=1
                            if completed%100==0:budget()
                        gzwrite(f'{ff}/cohort_{rep}.json.gz',dict(configuration=view,model=model,fold=fold,rep=rep,seed=seed(vi,mi,fold,rep),provided_glyphs_and_word_counts=True,complete_free_generation=False,records=batch,rng_state_after=rng.getstate()));checkpoints+=1;active=None;budget()
                    print(view,model,fold,'all39cutcohorts checkpointed',round(time.monotonic()-start,2),flush=True)
            models={}
            for model in MODELS:
                cs=[]
                for rep,lines in enumerate(generated[model]):
                    c=cohort(lines);fixed_totals(observed,c);write(f'{folder}/{model}/cohort_{rep}_statistics.json',c);cs.append(c)
                models[model]=comparison(observed,cs)
            result=dict(configuration=view,provided_glyphs_and_word_counts=True,complete_free_generation=False,models=models,max_density_trace_residual=maxdensity,max_transition_mass_residual=maxmass,all_group_glyph_count_opportunity_totals_fixed=True);write(f'{folder}/summary.json',result);configs.append(result);budget()
        outcomes={m:both_views([c['models'][m] for c in configs]) for m in MODELS};write('results/E1136/v1/summary.json',dict(model_results=outcomes,provided_glyphs_and_word_counts=True,complete_free_generation=False,configurations=configs));write('results/E1136/v1/complete.json',dict(complete=True,outcomes=outcomes,completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,output_bytes=BYTES));budget()
        write('results/E1136/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1136complete',outcomes,completed,checkpoints,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:
            active['error_record']=e.record() if isinstance(e,MaskCensor) else dict(type=type(e).__name__,message=str(e));gzwrite('results/E1136/v1/original_active_partial.json.gz',active)
        write('results/E1136/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),completed_lines=completed,checkpoints=checkpoints,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
