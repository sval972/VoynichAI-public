"""Exact new output-only TRAIN source list; old inputs/verifiers never followed."""
import json,gzip,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,sha,write,gz,check
REG='data/metadata/E1166_preregistration.json';LIST='data/metadata/E1166_proposed_sources.json'

def authorize():
    reg=load(REG);known=load(LIST)['sources']
    assert reg['sources']==known and len(known)==392
    assert reg['producer_passes_per_file']==reg['auditor_passes_per_file']==1
    for p in known:assert p.startswith(('results/E1137/v1/','results/E1165/v1/')) and p.endswith('.json.gz')
    check(reg['bindings']);return reg

class Reader:
    def __init__(self,out,phase,reg):
        if phase not in ('producer','auditor'):raise PermissionError('Exact new phase')
        self.reg=reg;self.seen=set();self.total=0
        write(f'{out}/{phase}_all_sources_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source_list_sha256=sha(LIST),phase=phase,new_pass_budget_consumed_per_named_file=1,source_count=392,unused_passes_retired_on_failure=True,old_scopes_unchanged=True))
    def read(self,path):
        if path not in self.reg['sources'] or path in self.seen:raise PermissionError('No unlisted/second source pass')
        self.seen.add(path);b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==self.reg['sources'][path]
        raw=gzip.decompress(b);assert len(raw)<=64*1024**2;self.total+=len(raw);assert self.total<=2*1024**3
        return json.loads(raw)
