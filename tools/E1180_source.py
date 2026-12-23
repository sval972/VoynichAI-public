"""Source/geometry/count-kernel only: never score an actual G string."""
import sys,time,copy
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1180_io as io,E1180_oracle as oracle
from src.statistics import count_hidden as prod
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1178_work import validate_models

def main(audit=False):
    reg=io.authorize('source');phase='auditor' if audit else 'producer';out=io.BASE+'/source';start=time.monotonic();reader=None;active=None
    if audit:io.check(io.load(out+'/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Source time/storage cap'
    def output(path,obj):
        nonlocal charged
        target=out+'/v1/'+path
        if audit:io.near(obj,io.readgz(target),path)
        else:io.write(target,obj,True);charged+=(R/target).stat().st_size
        budget()
    try:
        reader=io.Reader('source',phase,reg);packet=reader.read(io.MODEL);models=copy.deepcopy(packet['models']);validate_models(models)
        frames={v:reader.read(f'results/E1165/v1/{v}/frame.json.gz') for v in io.VIEWS};split=io.load('data/metadata/folio_split.json');folds=io.load('data/metadata/E005_development_folds.json')['folds']
        support={v:io.validate_frame(rows,split,folds,io.ALPHABET) for v,rows in frames.items()};assert support=={'ZL_EVA':dict(lines=682,groups=43,words=5682),'IT_EVA':dict(lines=1575,groups=45,words=14251)}
        G={v:io.project(rows) for v,rows in frames.items()};geometry={v:io.validate_G(rows,split,folds) for v,rows in G.items()};diagnostics=[]
        for v in io.VIEWS:
            for f in models[v]:
                fold=f['fold'];query={r['group'] for r in G[v] if r['fold']==fold};allowed=set(reg['fit_groups'][v][str(fold)]);assert not query&allowed and {r['group'] for r in G[v] if r['fold']!=fold}<=allowed
                max_k=max(64,max(r['glyphs'] for r in G[v] if r['fold']==fold)+1);f['extended_kernels']={}
                for m in prod.MODELS:
                    f['extended_kernels'][m]={}
                    for c in ('A','B'):
                        active=dict(view=v,fold=fold,model=m,component=c,max_query_K=max_k)
                        snapshot=f['profiles'][c] if m=='FULL_PROFILE' else f['global_snapshot'];bias=None if m=='FULL_PROFILE' else f['bias_fits'][c]
                        k=oracle.boundary(snapshot,bias,max_k,start+900) if audit else prod.boundary(FrozenRows(snapshot) if bias is None else TiltRows(snapshot,bias),max_k)
                        d={x:k.pop(x) for x in list(k) if x in ('solve_residual','mass_residual','absorption')};diagnostics.append(dict(**active,diagnostics=d));old=f['kernels']['models'][m][c]
                        io.near(k['count_logs'][1:65],old['word_count_log_probabilities'][1:65],'count_normalizer');io.near(k['r0'],old['arrival_mass'],'arrival');io.near(k['e0'],old['first_word_end_probability'],'arrival_end');f['extended_kernels'][m][c]=k;budget()
                print('E1180 source',phase,v,fold,'maxK',max_k,flush=True)
        # Original packet retained as a nested value, not followed as filesystem bindings.
        output('models_extended.json.gz',dict(original_packet=packet,models=models,parent_sources=reg['sources'],fit_groups=reg['fit_groups']))
        for v in io.VIEWS:output(v+'/G_records.json.gz',G[v])
        templates={v:[{k:x for k,x in r.items() if k!='G_tail'} for r in rows] for v,rows in G.items()}
        output('cost_packet.json.gz',dict(models=models,fit_groups=reg['fit_groups'],templates=templates,actual_G_or_K_present=False,parent_sources=reg['sources']))
        output('geometry.json.gz',dict(original_support=support,projected=geometry,no_actual_G_likelihood_computed=True))
        receipt=dict(seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total,actual_G_likelihoods=0)
        io.write(out+'/'+phase+'_kernel_diagnostics.json.gz',diagnostics,True)
        if audit:io.write(out+'/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(out+'/complete.json',receipt);io.write(out+'/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/out/'v1').rglob('*') if p.is_file()}))
        print('E1180 source',phase,'COMPLETE',receipt,flush=True)
    except BaseException as ex:
        if active:io.write(out+'/'+phase+'_original_active_partial.json',active)
        io.write(out+'/'+phase+'_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True));raise
if __name__=='__main__':main('--audit'in sys.argv)
