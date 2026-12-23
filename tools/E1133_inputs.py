"""Named derived TRAIN/model and old fullgroup-score alignment only."""
from tools.E1131_inputs import load,gz,sha,verify as prior_verify,records,inputs,named,VIEWS
def verify(packet):
    for p,h in packet['bindings'].items():
        if p.startswith(('results/E1132/','results/E1133/')):
            assert '..' not in p.split('/') and ':' not in p and sha(p)==h,p
        else:prior_verify(dict(bindings={p:h}))
def words(row):
    s=row['stream'];bounds=(0,*row['cuts'],len(s));return [''.join(s[a:b]) for a,b in zip(bounds,bounds[1:])]
def validate_group(old,rows):
    by={r['source_index']:r for r in rows};sources=old['source_rows']
    if len(by)!=len(rows) or len({r['source_index'] for r in sources})!=len(sources) or set(by)!={r['source_index'] for r in sources}:raise ValueError('Distinct exact original group source identities')
    if old['lines']!=len(rows) or old['glyphs']!=sum(len(r['stream']) for r in rows) or {r['group'] for r in rows}!={old['group']} or {r['fold'] for r in rows}!={old['fold']}:raise ValueError('Original group/fold/line/glyph metadata')
    for s in sources:
        r=by[s['source_index']]
        if any(s[k]!=r[k] for k in ('source_index','locus','page','group','fold','n_gaps')) or s['k']!=len(r['cuts'])+1 or s['l']!=len(r['stream']):raise ValueError('Original source count/identity disagreement')
    return sorted(rows,key=lambda r:r['source_index'])
def group_baselines(view,rows):
    manifest=load('results/E1129/manifest.json');by={}
    prefix=f'results/E1129/v1/{view}/group_'
    for p in sorted(q for q in manifest['bindings'] if q.startswith(prefix) and q.endswith('.json.gz')):
        old=named(p,manifest,True);g=old['group'];assert g not in by;rs=validate_group(old,[r for r in rows if r['group']==g]);by[g]=dict(original=old,rows=rs,path=p,sha256=sha(p))
    assert set(by)=={r['group'] for r in rows};return dict(sorted(by.items()))
