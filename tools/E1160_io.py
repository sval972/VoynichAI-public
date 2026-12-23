"""Two fixed derived TRAIN scalar-frame passes, no original input reopening."""
import json,gzip,hashlib,math
from datetime import datetime,timezone
from tools.E1151_io import R,load,write,sha,check,models
REG='data/metadata/E1160_preregistration.json'
SOURCES={'results/E1157/v1/ZL_EVA/scalar_leaf_frame.json.gz':'e545a86bcc91ff2a8113c2993add01238e0201e9b8ff329fa92e118893a24354','results/E1157/v1/IT_EVA/scalar_leaf_frame.json.gz':'47380a954b5282ae9376e999a9679354f4f4fcc4fc42227acca33478b54b2967'}

def allowed(p):return p in SOURCES

def source(out,phase,view,reg):
    p=f'results/E1157/v1/{view}/scalar_leaf_frame.json.gz'
    if not allowed(p) or phase not in ('producer','auditor') or reg['sources']!=SOURCES:raise PermissionError('Exact new TRAIN scalar scope')
    write(f'{out}/{phase}_{view}_started.json',dict(utc=datetime.now(timezone.utc).isoformat(),source=p,sha256=SOURCES[p],new_study='E1160',one_pass_only=True))
    b=(R/p).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==SOURCES[p];raw=gzip.decompress(b);assert len(raw)<=64*1024**2;return json.loads(raw)

def project(packet,split,fit,view):
    out=[];seen=set()
    for g in packet['groups']:
        name=g['group'];f=g['fold'];n=g['lines'];words=g['observed_words']
        if name in seen or type(f)is not int or f not in range(5) or g['analysis_role']!='train' or split[name]['split']!='train' or name in fit[view][str(f)]:raise ValueError('Distinct original TRAIN/excluded groups')
        if type(n)is not int or n<1 or type(words)is not int or words<2*n:raise ValueError('Original lines and excess counts')
        seen.add(name);old=g['common_count_log_probability'];assert math.isfinite(old) and old<=0;out.append(dict(group=name,fold=f,n=n,S=words-2*n,old_count_log_probability=old,analysis_role='train'))
    out.sort(key=lambda g:g['group']);sizes={str(f):sum(g['fold']==f for g in out) for f in range(5)};ready=dict(groups=len(out),lines=sum(g['n'] for g in out),fold_group_counts=sizes,ready=all(n>=3 for n in sizes.values()) and sum(g['n'] for g in out)>=100);return out,ready
