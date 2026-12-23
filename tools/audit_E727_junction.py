"""Literal prefix-pruned enumeration independent of producer graph/helpers."""
from pathlib import Path
from datetime import datetime,timezone
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:
    verify_bindings(load('data/metadata/E727_'+n+'.json')['bindings'])
models=load('results/E727/v1/systems.json');assert len(models)==6
expected_words=[[[0],[0,0],[1]],[[0],[0,0],[1]],[[0],[1],[0,1]],[[0,1],[1,0]],[[0],[1]],[[0],[1]]]
assert [m['words'] for m in models]==expected_words
assert [[r['id'] for r in m['rules']] for m in models]==[[],['FUSE'],['PREFIX'],['CONTEXT'],['DELETE'],['A','B']]

def analyses(model,y):
    # No state memoisation, no graph, no imported producer emission routine.
    rules=[dict(id='OPTION',kind='OPTION',x=[],u=[],v=[],w=[])]+model['rules']
    found=[];stack=[((),(),[],[])];bound=2*len(y)+2
    while stack:
        consumed,anticipated,words,ids=stack.pop()
        if len(words)>=bound:continue
        for wi,zz in enumerate(model['words']):
            z=tuple(zz)
            for r in rules:
                for middle_length in range(len(z)+1):
                    middle=z[len(anticipated):len(anticipated)+middle_length]
                    if len(middle)!=middle_length:continue
                    if z!=anticipated+middle+tuple(r['x'])+tuple(r['u']):continue
                    out=consumed+middle+tuple(r['x'])+tuple(r['w'])
                    if tuple(y[:len(out)])!=out:continue
                    current=(tuple(words+[wi]),tuple(ids+[r['id']]))
                    if r['kind']!='JOIN' and out==y:found.append(current)
                    if r['kind']!='FINAL':stack.append((out,tuple(r['v']),words+[wi],ids+[r['id']]))
    assert len(found)==len(set(found))
    return set(found)

rows=readgz('results/E727/v1/small_grid.jsonl.gz');assert len(rows)==186
assert [(r['system'],r['surface']) for r in rows]==[(m,list(y)) for m in range(6) for n in range(5) for y in itertools.product((0,1),repeat=n)]
count=0;witnesses=0
for row in rows:
    y=tuple(row['surface']);expected=analyses(models[row['system']],y);count+=len(expected)
    assert row['status']=='EXACT' and int(row['count'])==len(expected)
    observed={(tuple(w['words']),tuple(w['rules'])) for w in row['witnesses']}
    assert len(observed)==len(row['witnesses'])==min(16,len(expected)) and observed<=expected
    assert row['witnesses_truncated']==(len(expected)>len(observed))
    rules={r['id']:r for r in models[row['system']]['rules']};rules['OPTION']=dict(kind='OPTION',x=[],u=[],v=[],w=[])
    for w in row['witnesses']:
        previous=();pieces=[]
        for k,(wi,rid) in enumerate(zip(w['words'],w['rules'])):
            z=tuple(models[row['system']]['words'][wi]);rr=rules[rid];ee=tuple(w['emissions'][k]);middle_length=len(z)-len(previous)-len(rr['x'])-len(rr['u'])
            assert middle_length>=0
            ss=z[len(previous):len(previous)+middle_length]
            assert z==previous+ss+tuple(rr['x'])+tuple(rr['u']) and ee==ss+tuple(rr['x'])+tuple(rr['w'])
            previous=tuple(rr['v']);pieces+=list(ee)
        assert not previous and pieces==list(y);witnesses+=1
large=load('results/E727/v1/large_ambiguity.json');compositions=[1,1]
for n in range(2,101):compositions.append(compositions[-1]+compositions[-2])
assert int(large['count'])==compositions[100] and large['status']=='EXACT' and large['witnesses_truncated'] and len(large['witnesses'])==3
for w in large['witnesses']:
    assert sum(1+i for i in w['words'])==100 and all(r=='OPTION' for r in w['rules'])
    assert w['emissions']==[[0]*(1+i) for i in w['words']]
censors=load('results/E727/v1/censors.json');assert len(censors)==3
assert all(c['status']=='CENSORED_GRAPH' and c['count'] is None and c['witnesses_truncated'] is None for c in censors)
s=load('results/E727/v1/summary.json');assert s['small_analyses']==count and s['small_witnesses']==witnesses
assert load('results/E727/v1/scientific_tests.json')['all_complete']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,grid_queries=186,independently_enumerated_analyses=count,checked_small_witnesses=witnesses,checked_large_witnesses=3,large_count=str(compositions[100]),explicit_censors=3,producer_graph_or_emission_imported=False,limits='Bounded supplied artificial systems and formal source counterexample. No Sanskrit rule inventory, probabilistic ranking, cipher key, native reading or linguistic proof claim.')
p=Path('results/E727/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
