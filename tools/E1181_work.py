"""All counts inside each class and fold, probabilities mixed once per leaf."""
import sys,time,math,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1181_io as io,E1180_oracle as oracle
from src.statistics import count_hidden as prod,count_hidden_transport as transport
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.hidden_spaces import bootstrap
from tools.E1177_oracle import bootstrap as audit_bootstrap

def evaluate(rows,models,audit,output,budget,progress):
    frozen=hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest();engine=oracle if audit else prod;configs=[]
    for vi,v in enumerate(io.VIEWS):
        fs=sorted(models[v],key=lambda f:f['fold']);assert [f['fold'] for f in fs]==list(range(5));projectors={}
        for f in fs:
            laws={m:{c:((LineOracle(f['profiles'][c]) if m=='FULL_PROFILE' else TiltOracle(f['global_snapshot'],f['bias_fits'][c])) if audit else (FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]))) for c in ('A','B')} for m in prod.MODELS}
            projectors[f['fold']]={m:{c:engine.Projector(laws[m][c],f['extended_kernels'][m][c]) for c in ('A','B')} for m in prod.MODELS}
        groups=[]
        for group in sorted({r['group'] for r in rows[v]}):
            selected=sorted((r for r in rows[v] if r['group']==group),key=lambda r:r['source_index']);polys={f['fold']:{m:{c:[] for c in ('A','B')} for m in prod.MODELS} for f in fs};refs=[];active=dict(view=v,group=group);progress(active)
            for r in selected:
                assert set(r)=={'source_index','locus','page','group','analysis_role','G_tail','glyphs'} and r['analysis_role']=='validation' and len(r['G_tail'])==r['glyphs'];record=dict(**r,fold_components={})
                for f in fs:
                    rec={};record['fold_components'][str(f['fold'])]=rec
                    for m in prod.MODELS:
                        rec[m]={}
                        for c in ('A','B'):
                            z=projectors[f['fold']][m][c].line(r['G_tail']);rec[m][c]=z;polys[f['fold']][m][c].append(z['log_poisson_excess_coefficients'])
                path=f'{v}/line_{r["source_index"]}.json.gz';output(path,record);refs.append(path);budget()
            fold_records=[];parameters=[]
            for f in fs:
                cs={}
                for m in prod.MODELS:
                    cs[m]={}
                    for c in ('A','B'):
                        def partial(x):progress(dict(**active,fold=f['fold'],model=m,component=c,partial=x))
                        cs[m][c]=engine.group_component(polys[f['fold']][m][c],f['mu'],budget,partial)
                fold_records.append(dict(fold=f['fold'],mu=f['mu'],prior_A=f['prior_A'],components=cs));parameters.append(dict(fold=f['fold'],prior_A=f['prior_A'],component_logs={m:{c:cs[m][c]['log_probability'] for c in ('A','B')} for m in prod.MODELS}))
            result=dict(group=group,lines=len(selected),glyphs=sum(r['glyphs'] for r in selected),source_indices=[r['source_index'] for r in selected],line_records=refs,fold_components=fold_records,**transport.integrate(parameters,audit));output(f'{v}/group_{group}.json.gz',result);groups.append(result);progress(None);print('E1181',v,group,'complete',flush=True)
        b=(audit_bootstrap if audit else bootstrap)(groups,1181000+vi);output(f'{v}/bootstrap.json.gz',b);configs.append(dict(view=v,groups=len(groups),lines=sum(g['lines'] for g in groups),glyphs=sum(g['glyphs'] for g in groups),summary=b['summary']))
    assert hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest()==frozen
    return dict(outcome=transport.decision([c['summary'] for c in configs]),configurations=configs,original_K_supplied=False,firstword_and_all_tail_spaces_hidden=True,fold_and_class_once_per_leaf=True,shared_original_count_law_integrated_inside_components=True,newfit=False,parameter_immutability_verified=True,reused_not_pristine=True)

def main(stage,audit=False):
    assert stage in ('cost','native');reg=io.authorize(stage);phase='auditor' if audit else 'producer';out=io.BASE+'/'+stage;reader=None;active=None;start=time.monotonic()
    if audit:io.check(io.load(out+'/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file());initial=charged
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Complete time/storage cap'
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
            packet=reader.read(next(iter(reg['sources'])));assert packet['actual_G_or_K_present']is False;models=packet['models'];rows={}
            for v,ts in packet['templates'].items():
                rows[v]=[]
                for t in ts:
                    assert set(t)=={'source_index','locus','page','group','analysis_role','glyphs'}
                    G=''.join(io.ALPHABET[(7*i+3*t['source_index']+11*(i//5))%len(io.ALPHABET)] for i in range(t['glyphs']));rows[v].append(dict(**t,G_tail=G))
            output('invented_inputs.json.gz',rows)
        else:
            packet=reader.read(io.BASE+'/source/v1/models_extended.json.gz');models=packet['models'];rows={v:reader.read(io.BASE+f'/source/v1/{v}/G_records.json.gz') for v in io.VIEWS};split=io.load('data/metadata/folio_split.json');output('source_support.json.gz',{v:io.validate_G(rs,dict(groups=io.GROUPS,pages=io.PAGES),split) for v,rs in rows.items()})
        summary=evaluate(rows,models,audit,output,budget,progress);output('summary.json.gz',summary);receipt=dict(seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total,new_output_bytes=charged-initial,owned_strings_only=stage=='cost',outcome=summary['outcome'])
        if audit:io.write(out+'/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(out+'/complete.json',receipt);io.write(out+'/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/out/'v1').rglob('*') if p.is_file()}))
        print('E1181',stage,phase,'COMPLETE',receipt,flush=True)
    except BaseException as ex:
        if active:io.write(out+'/'+phase+'_original_active_partial.json.gz',active,True)
        io.write(out+'/'+phase+'_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_retired=True));raise
if __name__=='__main__':main('cost' if '--cost'in sys.argv else 'native','--audit'in sys.argv)
