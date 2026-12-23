"""Restricted frozen TRAIN mask factors and source identities; no VAL paths."""
from tools.E1124_inputs import load,gz,sha,records,partition,IDENTITY
VIEWS=('ZL_EVA','IT_EVA');MODELS=('GAP4_CUT','CONT_CUT')
def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1126,1136))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Raw/protected/closed source binding refused: '+p)
        assert sha(p)==h,p
def sources(view):
    rs=records(view,load('results/E1122/manifest.json'))
    for r in rs:r.pop('old_prediction');r.pop('reset')
    return rs
def named(p,manifest,compressed=False):
    assert p in manifest['bindings'] and sha(p)==manifest['bindings'][p],p
    return gz(p) if compressed else load(p)
def fold_sources(view,fold,rows):
    m22=load('results/E1122/manifest.json');m24=load('results/E1124/manifest.json');fit,target=partition(rows,fold);cp=f'results/E1124/v1/{view}/model_fold{fold}.json.gz';model=named(cp,m24,True)
    assert model['fit_source_indices']==[r['source_index'] for r in fit] and model['evaluation_source_indices']==[r['source_index'] for r in target];assert set(model['fit_groups']).isdisjoint(model['evaluation_groups']);out=[]
    for r in target:
        p=r['original_prediction_path'];old=named(p,m22,True);pp=f'results/E1124/v1/{view}/fold{fold}/prediction_{r["source_index"]}.json.gz';c=named(pp,m24,True)
        assert all(c[k]==old[k]==r[k] for k in IDENTITY) and c['stream']==old['stream']==list(r['stream']);assert c['model_path']==cp and c['model_sha256']==sha(cp)
        gap=old['predictions']['GAP4_FREE'];cont=c['prediction'];assert gap['all_masks'] and cont['all_masks'] and not gap['held_count_input'] and not cont['held_count_input']
        out.append(dict(**{k:r[k] for k in IDENTITY},stream=list(r['stream']),provided_word_count=len(r['cuts'])+1,gap_probabilities=gap['marginals'],continuous=cont,
            bindings={q:sha(q) for q in (p,r['original_evaluation_path'],pp,cp)}))
    return model['model']['lm'],out
def seed(vi,mi,fold,rep):return 1136000+1000000*vi+100000*mi+1000*fold+rep
def fixed_totals(observed,generated):
    a={r['group']:r for r in observed['groups']};b={r['group']:r for r in generated['groups']}
    if a.keys()!=b.keys() or any(a[g][k]!=b[g][k] for g in a for k in ('lines','words','glyphs','all_pairs')):raise ValueError('Original group glyph/count/opportunity totals must be exact')
