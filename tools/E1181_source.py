"""Frozen protected projection and same-kernel extension, no actual G likelihood."""
import sys,time,copy,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1181_io as io,E1180_oracle as oracle
from src.statistics import count_hidden as prod,count_hidden_transport as transport
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows

def extend(models,needed,audit,budget=lambda:None,progress=lambda x:None):
    result=copy.deepcopy(models);diagnostics=[]
    for v in io.VIEWS:
        assert len(result[v])==5 and {f['fold'] for f in result[v]}==set(range(5))
        for f in result[v]:
            for m in prod.MODELS:
                for c in ('A','B'):
                    old=f['extended_kernels'][m][c];max_k=max(old['max_query_K'],needed[v]);active=dict(view=v,fold=f['fold'],model=m,component=c,max_query_K=max_k);progress(active)
                    assert tuple(old['glyphs'])==io.ALPHABET and len(old['count_logs'])==old['max_query_K']+1
                    if max_k>old['max_query_K']:
                        snap=f['profiles'][c] if m=='FULL_PROFILE' else f['global_snapshot'];bias=None if m=='FULL_PROFILE' else f['bias_fits'][c]
                        k=oracle.boundary(snap,bias,max_k) if audit else prod.boundary(FrozenRows(snap) if bias is None else TiltRows(snap,bias),max_k)
                        d={x:k.pop(x) for x in list(k) if x in ('absorption','solve_residual','mass_residual')}
                        assert max(abs(x-y) for x,y in zip(k['count_logs'][1:len(old['count_logs'])],old['count_logs'][1:]))<=1e-9
                        for name in ('e0','r0','end','B'):assert float(np.max(np.abs(np.asarray(k[name])-np.asarray(old[name]))))<=1e-10
                        f['extended_kernels'][m][c]=k;diagnostics.append(dict(**active,extended=True,diagnostics=d))
                    else:diagnostics.append(dict(**active,extended=False,authenticated_previous_cache=True))
                    budget()
            print('E1181 source',v,'fold',f['fold'],'kernel coverage complete',flush=True)
    return result,diagnostics

def main(audit=False):
    reg=io.authorize('source');phase='auditor' if audit else 'producer';out=io.BASE+'/source';reader=None;active=None;start=time.monotonic()
    if audit:io.check(io.load(out+'/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2,'Source stage cap'
    def progress(x):
        nonlocal active
        active=x
    def output(path,obj):
        nonlocal charged
        target=out+'/v1/'+path
        if audit:io.near(obj,io.readgz(target),path)
        else:io.write(target,obj,True);charged+=(R/target).stat().st_size
        budget()
    try:
        reader=io.Reader('source',phase,reg);packet=reader.read(io.MODEL);split=io.load('data/metadata/folio_split.json');rows={v:transport.project(reader.lines(v),reg,split,io.ALPHABET,audit) for v in io.VIEWS};support={v:io.validate_G(rs,reg,split) for v,rs in rows.items()};assert [support[v]['lines'] for v in io.VIEWS]==[307,702]
        needed={v:support[v]['max_glyphs']+1 for v in io.VIEWS};models,diagnostics=extend(packet['models'],needed,audit,budget,progress)
        output('models_extended.json.gz',dict(models=models,parent_sources=reg['sources']))
        for v in io.VIEWS:output(v+'/G_records.json.gz',rows[v])
        templates={v:[{k:x for k,x in r.items() if k!='G_tail'} for r in rs] for v,rs in rows.items()}
        output('cost_packet.json.gz',dict(models=models,templates=templates,actual_G_or_K_present=False,parent_sources=reg['sources']))
        output('geometry.json.gz',dict(support=support,actual_G_likelihoods=0));io.write(out+'/'+phase+'_kernel_diagnostics.json.gz',diagnostics,True)
        receipt=dict(seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total,actual_G_likelihoods=0)
        if audit:io.write(out+'/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(out+'/complete.json',receipt);io.write(out+'/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/out/'v1').rglob('*') if p.is_file()}))
        print('E1181 source',phase,'COMPLETE',receipt,flush=True)
    except BaseException as ex:
        if active:io.write(out+'/'+phase+'_original_active_partial.json',active)
        io.write(out+'/'+phase+'_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_retired=True));raise
if __name__=='__main__':main('--audit'in sys.argv)
