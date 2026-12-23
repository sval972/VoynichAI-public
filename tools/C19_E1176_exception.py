"""Unactivated exact-prior proposal; separate actual human grant is mandatory."""
import sys,time,json,gzip,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1176_io as old
from tools.E1176_work import evaluate
from tools.E1176_exact_prior_adapter import engine
from src.statistics import lexical_successor as core
REG='data/metadata/C19_E1176_exception_proposal_freeze.json'
AUTH='data/metadata/C19_E1176_exact_prior_authority.json'
OUT='results/C19_E1176_exact_prior'
SCOPE='C19_E1176_EXACT_PRIOR_EXCEPTION_V1'

def authorize():
    if not (R/AUTH).is_file():raise PermissionError('Exact closed-source exception has no actual human grant')
    auth=old.load(AUTH);reg=old.load(REG)
    assert auth['scope']==SCOPE and auth['answer']=='Authorize this exact schema-only exception'
    assert auth['questionItemId'] and auth['protocol_sha256']==reg['protocol_sha256']
    assert reg['sources']==old.SOURCES and reg['passes_per_file']==dict(producer=1,auditor=1)
    assert reg['qualification']['feasible'] and reg['qualification']['all_v2_owned_outputs_unchanged']
    old.check(reg['bindings'])
    return reg

class Reader:
    def __init__(self,phase,reg):
        assert phase in ('producer','auditor') and reg['sources']==old.SOURCES
        self.seen=set();self.total=0
        old.write(f'{OUT}/{phase}_sources_started.json',dict(scope=SCOPE,phase=phase,sources=old.SOURCES,one_pass_each=True,unused_retired_on_failure=True,original_E1176_closed=True))
    def read(self,path):
        if path not in old.SOURCES or path in self.seen:raise PermissionError('Unlisted/repeated source pass')
        self.seen.add(path);p=(R/path).resolve();assert p.is_relative_to(R)
        b=p.read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==old.SOURCES[path]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw);assert self.total<=256*1024**2
        return json.loads(raw)

def main(audit=False):
    reg=authorize();phase='auditor' if audit else 'producer';start=time.monotonic();reader=None;active=None
    if audit:old.check(old.load(f'{OUT}/production_freeze.json')['bindings'])
    def budget():assert time.monotonic()-start<900 and sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<128*1024**2
    def output(path,x):
        target=f'{OUT}/v1/{path}'
        if audit:old.near(x,old.readgz(target),path)
        else:old.write(target,x,True)
        budget()
    def progress(x):
        nonlocal active
        active=x
    try:
        reader=Reader(phase,reg);bundle=reader.read(old.MODEL)['models'];frames={v:reader.read(f'results/E1165/v1/{v}/frame.json.gz') for v in old.VIEWS}
        split=old.load('data/metadata/folio_split.json');folds=old.load('data/metadata/E005_development_folds.json')['folds']
        supports={v:old.validate_frame(rows,split,folds,core.ALPHABET) for v,rows in frames.items()}
        assert supports=={'ZL_EVA':dict(lines=682,groups=43,words=5682),'IT_EVA':dict(lines=1575,groups=45,words=14251)}
        output('source_support.json.gz',supports)
        summary=evaluate(frames,bundle,reg['fit_groups'],engine(audit),output,budget,progress);output('summary.json.gz',summary)
        receipt=dict(outcome=summary['outcome'],seconds=time.monotonic()-start,named_sources=len(reader.seen),decoded_bytes=reader.total,scope=SCOPE,original_partial_unchanged=True)
        if audit:old.write(f'{OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            old.write(f'{OUT}/complete.json',receipt)
            old.write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():old.sha(p.relative_to(R)) for p in (R/OUT/'v1').rglob('*') if p.is_file()}))
        print(SCOPE,phase,summary['outcome'],flush=True)
    except BaseException as ex:
        if active:old.write(f'{OUT}/{phase}_original_active_partial.json.gz',active,True)
        old.write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True,original_partial=True))
        raise
if __name__=='__main__':main('--audit' in sys.argv)
