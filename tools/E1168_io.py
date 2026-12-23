"""One fresh derived TRAIN-frame pass/phase; no original E030 verify/access."""
import gzip,json,hashlib
from datetime import datetime,timezone
from tools.E1151_io import R,load,write,sha,check,gz
REG='data/metadata/E1168_preregistration.json';SOURCE='results/E1152/v1/frame.json.gz';HASH='36dc823d15a391f851bbe8a2ec26e95e3c9102f8e2fb6b51ac8e50023f80c83c'

def authorize():
    reg=load(REG)
    if reg['sources']!={SOURCE:HASH} or reg['producer_passes_per_file']!=1 or reg['auditor_passes_per_file']!=1:raise PermissionError('Exact new derived TRAIN scope')
    check(reg['bindings']);return reg

def marker(out,phase,reg):
    if phase not in ('producer','auditor') or reg['sources']!={SOURCE:HASH}:raise PermissionError('Frozen new phase/source')
    write(f'{out}/{phase}_source_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=SOURCE,sha256=HASH,one_pass_only=True,new_study='E1168',old_original_source_budgets_unchanged=True))

def source(out,phase,reg):
    marker(out,phase,reg);b=(R/SOURCE).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==HASH;raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return json.loads(raw)
