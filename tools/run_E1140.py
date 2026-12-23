"""First causal onset fits and proper complete-group scores with commoncountlaw."""
import sys,time,math,unittest
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1140_io import load,sha,verify,inputs,identity,fold_spec,group_baselines,VIEWS,save
from src.statistics.causal_onset import OnsetRows,OnsetHarmonics,raw_score,bootstrap,decision
from src.statistics.productive_q_words import START

def main():
    start=time.monotonic();reg=load('data/metadata/E1140_preregistration.json');verify(reg);assert load('data/metadata/E1140_qualification.json')['feasible'];tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_causal_onset.py'));assert tests.wasSuccessful()
    paths=['src/statistics/causal_onset.py','tools/E1140_onset_oracle.py','tools/E1140_io.py','tools/run_E1140.py','tools/audit_E1140.py','tools/qualify_E1140.py','tests/test_causal_onset.py','data/metadata/E1140_qualification.json','tools/E1137_io.py','tools/E1136_inputs.py']
    save('data/metadata/E1140_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_nativefit=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}));out=R/'results/E1140/v1';out.mkdir(parents=True,exist_ok=False);nbytes=0;completed=0;fitted=0;active=None;maxraw=0.;maxbaseline=0.
    def write(p,x,compressed=False):
        nonlocal nbytes
        nbytes+=save(p,x,compressed);assert nbytes<reg['output_cap_bytes']
    def budget():assert time.monotonic()-start<reg['phase_seconds'],'900secondphasecap'
    write('results/E1140/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),causal_FIRST_to_BODY=True,first_space_role='FIRST',next_glyph_role='BODY',common_count_law='EXACT E1129SHAREDWORD',proper_complete_groups=True,newfits='only other-fold rolec2',initial_and_global_lowerorder_unchanged=True))
    try:
        configs=[]
        for vi,view in enumerate(VIEWS):
            folder=f'results/E1140/v1/{view}';(R/folder).mkdir();rows=inputs(view);baselines=group_baselines(view,rows);records=defaultdict(list)
            for f in range(5):
                active=dict(configuration=view,fold=f,stage='rolefit',records=[]);spec=fold_spec(view,f,rows);fitlines=[r['original_line'] for r in spec['fit']];law=OnsetRows(spec['snapshot'],fitlines);initial=law.row('FIRST',(START,START));z=sum(initial[u] for u in law.glyphs);assert {u:initial[u]/z for u in law.glyphs}==law.first;harm=OnsetHarmonics(law);fitted+=1;ff=f'{folder}/fold{f}';(R/ff).mkdir()
                fit=dict(snapshot=law.snapshot(),original_model_bindings=spec['bindings'],fit_source_indices=[r['source_index'] for r in spec['fit']],evaluation_source_indices=[r['source_index'] for r,b in spec['target']],fit_groups=sorted({r['group'] for r in spec['fit']}),evaluation_groups=sorted({r['group'] for r,b in spec['target']}),capacity={role:dict(nonempty_order2_rows=len(law.counts[role]),events=sum(sum(c.values()) for c in law.counts[role].values())) for role in ('FIRST','BODY')},absorption={role:dict(solve_residual=obj.solve_residual,mass_residual=obj.mass_residual) for role,obj in harm.processes.items()});write(f'{ff}/fit.json.gz',fit,True);budget()
                for r,b in spec['target']:
                    active=dict(configuration=view,stage='score',**identity(r),bindings=b['bindings']);line=r['original_line'];K=len(r['cuts'])+1;x=raw_score(law,line);dr=abs(x['GLOBAL_raw_log_probability']-b['GLOBAL_raw_log_probability']);maxraw=max(maxraw,dr);assert dr<=1e-9;newcount=harm.word_log(K);newcond=x['ONSET_raw_log_probability']-newcount;oldcond=b['GLOBAL_raw_log_probability']-b['GLOBAL_count_log_probability'];gain=newcond-oldcond;countdelta=newcount-b['GLOBAL_count_log_probability'];res=x['FIRST_raw_gain_nats']+x['BODY_raw_gain_nats']-countdelta-gain;assert abs(res)<=1e-9
                    item=dict(**identity(r),bindings=b['bindings'],word_count_charged_by_common_group_law=K,glyphs=len(r['stream']),GLOBAL_count_log_probability=b['GLOBAL_count_log_probability'],ONSET_count_log_probability=newcount,GLOBAL_conditional_spelling_log_probability=oldcond,ONSET_conditional_spelling_log_probability=newcond,gain_nats=gain,count_normalizer_difference_nats=countdelta,accounting_residual=res,**x);write(f'{ff}/prediction_{r["source_index"]}.json.gz',item,True);records[r['group']].append(item);completed+=1;active=None
                    if completed%25==0:budget()
                write(f'{ff}/word_count_logs.json',{str(k):v for k,v in sorted(harm.cache.items())});print(view,f,'causalrole fits/predictions saved',completed,round(time.monotonic()-start,2),flush=True)
            groups=[]
            for g,b in baselines.items():
                rs=records[g];old=b['original'];oldcond=math.fsum(r['GLOBAL_conditional_spelling_log_probability'] for r in rs);db=abs(oldcond-old['score']['conditional_character_log_probability']);maxbaseline=max(maxbaseline,db);assert db<=1e-8;newcond=math.fsum(r['ONSET_conditional_spelling_log_probability'] for r in rs);oldfull=old['score']['full_group_log_probabilities']['SHARED'];newfull=oldfull+newcond-oldcond;gain=math.fsum(r['gain_nats'] for r in rs);assert abs(newfull-oldfull-gain)<=1e-8;components={key:math.fsum(r[key] for r in rs) for key in ('FIRST_raw_gain_nats','BODY_raw_gain_nats','count_normalizer_difference_nats')};assert abs(components['FIRST_raw_gain_nats']+components['BODY_raw_gain_nats']-components['count_normalizer_difference_nats']-gain)<=1e-8
                z=dict(group=g,fold=old['fold'],lines=old['lines'],glyphs=old['glyphs'],source_indices=[r['source_index'] for r in rs],old_group_path=b['path'],old_group_sha256=b['sha256'],GLOBAL_conditional_spelling_log_probability=oldcond,ONSET_conditional_spelling_log_probability=newcond,COMMON_count_log_probability=oldfull-oldcond,GLOBAL_full_group_log_probability=oldfull,ONSET_full_group_log_probability=newfull,gain_bits=gain/math.log(2),components_nats=components);write(f'{folder}/group_{g}.json',z);groups.append(z)
            bs=bootstrap(groups,1140000+vi);write(f'{folder}/bootstrap.json',bs);summary=dict(configuration=view,groups=len(groups),lines=len(rows),glyphs=sum(g['glyphs'] for g in groups),summary=bs['summary']);write(f'{folder}/summary.json',summary);configs.append(bs['summary']);budget()
        outcome=decision(configs);write('results/E1140/v1/summary.json',dict(outcome=outcome,configurations=configs,common_count_law='EXACT E1129SHAREDWORD',proper_complete_groups=True));write('results/E1140/v1/complete.json',dict(complete=True,outcome=outcome,seconds=time.monotonic()-start,lines=completed,otherfold_rolefits=fitted,max_old_raw_baseline_residual=maxraw,max_old_group_conditional_residual=maxbaseline,output_bytes=nbytes));budget();save('results/E1140/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in out.rglob('*') if p.is_file()}));print('E1140complete',outcome,completed,fitted,round(time.monotonic()-start,2),flush=True)
    except BaseException as e:
        if active:active['error']=dict(type=type(e).__name__,message=str(e));write('results/E1140/v1/original_active_partial.json',active)
        write('results/E1140/v1/FAILED.json',dict(type=type(e).__name__,message=str(e),lines=completed,otherfold_rolefits=fitted,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
