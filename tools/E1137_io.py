"""Restricted TRAIN sources and identity/constraint accounting for E1137."""
import json,gzip
from collections import Counter
from tools.E1136_inputs import load,gz,sha,sources
from tools.E1124_inputs import R
VIEWS=('ZL_EVA','IT_EVA')

def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1126,1136,1137))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Forbidden source binding: '+p)
        assert sha(p)==h,p

def inputs(view):
    rows=sources(view)
    for r in rows:
        cuts=set(r['cuts']);r['original_line']=''.join((' ' if i in cuts else '')+u for i,u in enumerate(r['stream']));r['bindings']={p:sha(p) for p in (r['original_prediction_path'],r['original_evaluation_path'])}
    return rows

def identity(r):return {k:r[k] for k in ('source_index','locus','page','group','fold','n_gaps')}
def seed(vi,fold,rep):return 1137000+1000000*vi+1000*fold+rep

def gate(records):
    mobile=[r for r in records if r['support']['bag_mobile']];groups=sorted({r['group'] for r in mobile})
    return dict(lines=len(records),typeclass_variable_lines=sum(r['support']['typeclass_size']>1 for r in records),bag_mobile_lines=len(mobile),bag_mobile_groups=groups,passes=len(mobile)>=100 and len(groups)>=10)

def fixed(observed,generated):
    a={r['group']:r for r in observed['groups']};b={r['group']:r for r in generated['groups']};assert a.keys()==b.keys()
    for g in a:assert all(a[g][k]==b[g][k] for k in ('lines','words','glyphs','all_pairs'))

def save(path,obj,compressed=False):
    b=(json.dumps(obj,separators=(',',':'))+'\n').encode();b=gzip.compress(b,mtime=0) if compressed else b
    with (R/path).open('xb') as f:f.write(b)
    return len(b)
