"""Read only sealed E1122 derived TRAIN lines; explicit physical-fold isolation."""
import gzip,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
GLYPHS=tuple('abcdefghijklmnopqrstuvxyz')
IDENTITY=('source_index','locus','page','group','fold','n_gaps')
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def gz(p):return json.load(gzip.open(R/p,'rt',encoding='utf-8'))
def records(view,manifest):
    if view not in ('ZL_EVA','IT_EVA'):raise ValueError('Only two frozen TRAIN EVA views')
    prefix=f'results/E1122/v1/{view}/fold';paths=sorted(p for p in manifest['bindings'] if p.startswith(prefix) and '/prediction_' in p and p.endswith('.json.gz'))
    out=[];seen=set();groups={}
    for p in paths:
        ep=p.replace('/prediction_','/evaluation_')
        assert sha(p)==manifest['bindings'][p] and sha(ep)==manifest['bindings'][ep]
        original=gz(p);evaluation=gz(ep);identity={k:original[k] for k in IDENTITY}
        assert identity['source_index'] not in seen;seen.add(identity['source_index'])
        assert all(evaluation[k]==v for k,v in identity.items())
        assert evaluation['prediction_path']==p and evaluation['prediction_sha256']==sha(p)
        assert identity['fold'] in range(5) and f'/fold{identity["fold"]}/' in p
        assert groups.setdefault(identity['group'],identity['fold'])==identity['fold']
        stream=tuple(original['stream']);cuts=tuple(evaluation['cuts'])
        assert stream and set(stream)<=set(GLYPHS) and len(stream)-1==identity['n_gaps']
        assert cuts==tuple(sorted(set(cuts))) and all(0<i<len(stream) for i in cuts)
        assert original['predictions']['STATE_FREE']['all_masks'] and not original['predictions']['STATE_FREE']['held_count_input']
        out.append(dict(**identity,stream=stream,cuts=cuts,original_prediction_path=p,original_evaluation_path=ep,
            old_prediction=original['predictions']['STATE_FREE'],reset=evaluation['evaluation']['STATE_FREE']))
    assert out and {r['fold'] for r in out}==set(range(5))
    return sorted(out,key=lambda r:r['source_index'])
def partition(rows,fold):
    if fold not in range(5):raise ValueError('Original five folds only')
    fit=[r for r in rows if r['fold']!=fold];target=[r for r in rows if r['fold']==fold]
    if not fit or not target or {r['group'] for r in fit}&{r['group'] for r in target} or {r['source_index'] for r in fit}&{r['source_index'] for r in target}:
        raise ValueError('Nonempty disjoint physical-fold partition required')
    return fit,target
