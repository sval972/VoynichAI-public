from pathlib import Path
import sys,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E657_'+n+'.json')['bindings'])
check_guard('E657_SOURCEFREE_PREDICTION_QUALIFICATION')
rows=read('results/E657/v1/QUALIFICATION/all_questions.jsonl.gz');codes=['0','1','00','01','10','11']
ps=[[]]+[[[u,c]] for u in [0,1] for c in codes]+[[[0,a],[1,b]] for a,b in itertools.permutations(codes,2)]
expected={(tuple(map(tuple,p)),(a,b)) for p in ps for a,b in itertools.permutations(codes,2)}
seen=set();n=0
for c in rows:
    p=dict(c['partial']);t=dict(c['teacher']);k=(tuple(map(tuple,c['partial'])),(t[0],t[1]));assert k not in seen;seen.add(k)
    words=[''.join(w) for ell in range(1,5) for w in itertools.product('ab',repeat=ell)]
    assert [x['word'] for x in c['results']]==words
    for d in c['results']:
        us=[0 if ch=='a' else 1 for ch in d['word']];missing=sorted({u for u in us if u not in p});wrong=sorted({u for u in us if u in p and p[u]!=t[u]});truth=''.join(t[u] for u in us);pred=None if missing else ''.join(p[u] for u in us)
        assert d['result']==dict(status='ABSTAIN_UNASSIGNED' if missing else 'EXACT' if pred==truth else 'WRONG',unknown_characters=[],word_units=us,missing_units=missing,wrong_assigned_units=wrong,prediction=pred,truth=truth);n+=1
assert seen==expected and n==38700
s=load('results/E657/v1/QUALIFICATION/summary.json');assert s['all_complete'] and s['fixtures']==10 and s['map_pairs']==1290 and s['word_questions']==n
dump(Path('results/E657/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_all_partial_full_map_word_products',fixtures=10,map_pairs=1290,word_questions=n,no_producer_import=True));print(dict(audited=n))

