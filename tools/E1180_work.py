"""Whole-leaf exact count-hidden evaluation; no observed K field accepted."""
import sys,time,math,json,hashlib
from pathlib import Path
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1180_io as io,E1180_oracle as oracle
from src.statistics import count_hidden as prod
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.hidden_spaces import bootstrap
from tools.E1177_oracle import bootstrap as audit_bootstrap
from src.statistics.continuous_line import logsum

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_ADVANTAGE_WITH_COUNTS_HIDDEN'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_ADVANTAGE_WITH_COUNTS_HIDDEN'
    return 'UNRESOLVED_WITH_COUNTS_HIDDEN'

def evaluate(records,models,fit_groups,audit,output,budget,progress):
    frozen=hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest();engine=oracle if audit else prod;configs=[]
    for vi,view in enumerate(io.VIEWS):
        rows=records[view];groups=[]
        for r in rows:
            assert set(r)=={'source_index','locus','page','group','fold','analysis_role','G_tail','glyphs'} and len(r['G_tail'])==r['glyphs'] and r['analysis_role']=='train'
        for f in sorted(models[view],key=lambda x:x['fold']):
            fold=f['fold'];query={r['group'] for r in rows if r['fold']==fold};allowed=set(fit_groups[view][str(fold)]);assert not allowed&query and {r['group'] for r in rows if r['fold']!=fold}<=allowed
            laws={m:{c:((LineOracle(f['profiles'][c]) if m=='FULL_PROFILE' else TiltOracle(f['global_snapshot'],f['bias_fits'][c])) if audit else (FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]))) for c in ('A','B')} for m in prod.MODELS}
            projectors={m:{c:engine.Projector(laws[m][c],f['extended_kernels'][m][c]) for c in ('A','B')} for m in prod.MODELS};prior=float(F(f['prior_A']));logprior=[math.log(prior),math.log1p(-prior)]
            for group in sorted(query):
                selected=sorted((r for r in rows if r['group']==group),key=lambda r:r['source_index']);polys={m:{c:[] for c in ('A','B')} for m in prod.MODELS};refs=[];active=dict(view=view,fold=fold,group=group);progress(active)
                for r in selected:
                    rec=dict(**r,models={})
                    for m in prod.MODELS:
                        rec['models'][m]={}
                        for c in ('A','B'):
                            z=projectors[m][c].line(r['G_tail']);rec['models'][m][c]=z;polys[m][c].append(z['log_poisson_excess_coefficients'])
                    path=f'{view}/line_{r["source_index"]}.json.gz';output(path,rec);refs.append(path);budget()
                components={};joint={}
                for m in prod.MODELS:
                    components[m]={}
                    for c in ('A','B'):
                        def partial(x):progress(dict(**active,model=m,component=c,partial=x))
                        components[m][c]=engine.group_component(polys[m][c],f['mu'],budget,partial)
                    joint[m]=logsum(logprior[i]+components[m][c]['log_probability'] for i,c in enumerate(('A','B')))
                record=dict(group=group,fold=fold,lines=len(selected),glyphs=sum(r['glyphs'] for r in selected),source_indices=[r['source_index'] for r in selected],line_records=refs,components=components,group_log_probabilities=joint,mu=f['mu'],prior_A=f['prior_A'],gain_bits=(joint[prod.MODELS[0]]-joint[prod.MODELS[1]])/math.log(2))
                output(f'{view}/group_{group}.json.gz',record);groups.append(record);progress(None)
            print('E1180',view,'fold',fold,'complete',flush=True)
        groups.sort(key=lambda x:x['group']);b=(audit_bootstrap if audit else bootstrap)(groups,1180000+vi);output(f'{view}/bootstrap.json.gz',b);configs.append(dict(view=view,groups=len(groups),lines=sum(g['lines'] for g in groups),glyphs=sum(g['glyphs'] for g in groups),summary=b['summary']))
    assert hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest()==frozen
    return dict(outcome=decision([c['summary'] for c in configs]),configurations=configs,original_K_supplied=False,firstword_and_tail_spaces_hidden=True,shared_original_Gamma_WORD_count_law=True,newfit=False,parameter_immutability_verified=True,training_was_space_annotated=True)

def main(stage,audit=False):
    assert stage in ('cost','native');reg=io.authorize(stage);out=io.BASE+'/'+stage;phase='auditor' if audit else 'producer';reader=None;active=None;start=time.monotonic()
    if audit:io.check(io.load(out+'/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file());initial_charged=charged
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Frozen time/storage cap'
    def output(path,obj):
        nonlocal charged
        target=out+'/v1/'+path
        if audit:io.near(obj,io.readgz(target),path)
        else:io.write(target,obj,True);charged+=(R/target).stat().st_size
        budget()
    def progress(x):
        nonlocal active
        active=x
    try:
        reader=io.Reader(stage,phase,reg)
        if stage=='cost':
            packet=reader.read(next(iter(reg['sources'])));assert packet['actual_G_or_K_present']is False;models=packet['models'];fit_groups=packet['fit_groups'];records={}
            for v,ts in packet['templates'].items():
                records[v]=[]
                for t in ts:
                    assert set(t)=={'source_index','locus','page','group','fold','analysis_role','glyphs'}
                    G=''.join(io.ALPHABET[(i*7+t['source_index']*3+(i//5)*11)%len(io.ALPHABET)] for i in range(t['glyphs']));records[v].append(dict(**t,G_tail=G))
        else:
            packet=reader.read(io.BASE+'/source/v1/models_extended.json.gz');models=packet['models'];fit_groups=packet['fit_groups'];records={v:reader.read(io.BASE+f'/source/v1/{v}/G_records.json.gz') for v in io.VIEWS}
        if stage=='native':
            split=io.load('data/metadata/folio_split.json');folds=io.load('data/metadata/E005_development_folds.json')['folds'];support={v:io.validate_G(rows,split,folds) for v,rows in records.items()};output('source_support.json.gz',support)
        if stage=='cost':output('invented_inputs.json.gz',records)
        summary=evaluate(records,models,fit_groups,audit,output,budget,progress);output('summary.json.gz',summary)
        receipt=dict(seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total,new_output_bytes=charged-initial_charged,owned_strings_only=stage=='cost',outcome=summary['outcome'])
        if audit:io.write(out+'/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(out+'/complete.json',receipt);io.write(out+'/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/out/'v1').rglob('*') if p.is_file()}))
        print('E1180',stage,phase,'COMPLETE',receipt,flush=True)
    except BaseException as ex:
        if active:io.write(out+'/'+phase+'_original_active_partial.json.gz',active,True)
        io.write(out+'/'+phase+'_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True));raise
if __name__=='__main__':main('cost' if '--cost'in sys.argv else 'native','--audit'in sys.argv)
