"""Exactly four new length-statistic TRAINoutputs, no original source follow."""
import gzip,json,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,sha,write,gz,check
REG='data/metadata/E1167_preregistration.json'
SOURCES={
 'results/E1166/v1/ZL_EVA/sampled_support_frame.json.gz':'339165aa8c2236c9f48de5abdb40c6b3ab68fefc059e14942bb5025b0266ed49',
 'results/E1166/v1/ZL_EVA/observed_line_statistics.json.gz':'3eb738eea38fa81a0962206a2cd5401f53e8b9ea96ed33d7fe865eec23ecdd1b',
 'results/E1166/v1/IT_EVA/sampled_support_frame.json.gz':'4645adc358e4bd87bf713e40952e9f975a6ddf43c7ff64952023949480d06a0a',
 'results/E1166/v1/IT_EVA/observed_line_statistics.json.gz':'2738221cd33007d0f970413425ea194e06d7652344ac4e79cc966e02d72505ea'}

def authorize():
    reg=load(REG)
    if reg['sources']!=SOURCES or reg['producer_passes_per_file']!=1 or reg['auditor_passes_per_file']!=1:raise PermissionError('Exact new derived TRAINscope')
    check(reg['bindings']);return reg

class Reader:
    def __init__(self,out,phase,reg):
        if phase not in ('producer','auditor') or reg['sources']!=SOURCES:raise PermissionError('Exact phase/source list')
        self.reg=reg;self.seen=set()
        write(f'{out}/{phase}_sources_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),sources=SOURCES,new_passes_consumed_per_source=1,old_scopes_unchanged=True))
    def read(self,path):
        if path not in self.reg['sources'] or path in self.seen:raise PermissionError('No unlisted/second payload pass')
        self.seen.add(path);b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==self.reg['sources'][path]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return json.loads(raw)
