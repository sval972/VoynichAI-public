"""E1174 phase-specific read budgets; no original raw source/teacher following."""
from pathlib import Path
import json,gzip,hashlib
from datetime import datetime,timezone
from tools.E1171 import R,load,write,sha,readgz
REG1='data/metadata/E1174_stage1_preregistration.json'
OUT1='results/E1174_preparation'
SOURCES={
'results/E719/v1/TRAIN_source_rows.jsonl.gz':'2e80d5f8a2e3cd58b8905b12b94862f2dae89b086c7aae8e3d95910931cd7cdc',
'results/E1165/v1/ZL_EVA/frame.json.gz':'5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c',
'results/E1165/v1/IT_EVA/frame.json.gz':'420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b'}
def code_check(bindings):
    for p,h in bindings.items():
        if p in SOURCES or p.startswith(('data/raw/','data/processed/','data/images/','results/E1111/','results/E1117/')):raise PermissionError('No original-source/protected body in code/metadata verifier')
        assert sha(p)==h,p
def authorize1():
    x=load(REG1);assert x['sources']==SOURCES and x['passes_per_file']==dict(producer=1,auditor=1) and x['stage']=='SOURCE_FIT_ONLY';code_check(x['bindings']);return x
class OriginalReader:
    def __init__(self,phase,reg):
        assert phase in ('producer','auditor') and reg['sources']==SOURCES;self.seen=set();self.total=0
        write(f'{OUT1}/{phase}_original_sources_started.json',dict(study='E1174',stage='SOURCE_FIT_ONLY',phase=phase,sources=SOURCES,one_pass_reserved_each=True,unread_slots_retired_on_failure=True,old_scopes_unchanged=True,utc=datetime.now(timezone.utc).isoformat()))
    def read(self,p):
        if p not in SOURCES or p in self.seen:raise PermissionError('No unlisted/second original-source pass')
        self.seen.add(p);path=(R/p).resolve();assert path.is_relative_to(R.resolve());b=path.read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==SOURCES[p]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw)
        if p.endswith('.jsonl.gz'):
            lines=raw.splitlines();assert all(0<len(line)<=1024**2 for line in lines);return [json.loads(line) for line in lines]
        return json.loads(raw)

def contexts(alphabet):
    from src.statistics.unconditioned_rows import START,SPACE
    return [(START,b) for b in alphabet]+[(SPACE,b) for b in alphabet]+[(a,b) for a in alphabet for b in alphabet]+[(a,SPACE) for a in alphabet]
def compile_base(base):
    rows=[]
    for h in contexts(base.alphabet):
        options,ps=base.row(h);rows.append(dict(context=list(h),options=list(options),probabilities=[str(p) for p in ps],integer_cdf=list(base.cdfs[h][0]),cdf_denominator=base.cdfs[h][1]))
    return dict(snapshot=base.snapshot(),first_probabilities=[str(p) for p in base.first_prob],first_cdf=list(base.first_cdf[0]),first_denominator=base.first_cdf[1],rows=rows)
