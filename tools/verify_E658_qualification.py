from pathlib import Path
import sys,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.E658_independent_word_reading import independent_candidate,verify_witness
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','code_freeze','qualification_freeze']:verify_bindings(load('data/metadata/E658_'+n+'.json')['bindings'])
check_guard('E658_SOURCEFREE_INVERSE_READING_QUALIFICATION')
codes=['0','1','00','01','10','11'];ps=[[]]+[[[u,c]] for u in [0,1] for c in codes]+[[[0,a],[1,b]] for a,b in itertools.permutations(codes,2)]
words=[list(w) for n in range(1,5) for w in itertools.product([0,1],repeat=n)];raws=[''.join(w) for n in range(1,7) for w in itertools.product('01',repeat=n)]
expected={(tuple(map(tuple,p)),raw) for p in ps for raw in raws};seen=set();N=0;counts=collections.Counter()
for c in read('results/E658/v1/QUALIFICATION/questions.jsonl.gz'):
    p=dict(c['partial']);identity=(tuple(map(tuple,c['partial'])),c['raw']);assert identity not in seen;seen.add(identity)
    completions=[{0:a,1:b} for a,b in itertools.permutations(codes,2) if all({0:a,1:b}[u]==v for u,v in p.items())]
    for w,r in zip(words,c['word_results'],strict=True):
        possible=any(''.join(key[u] for u in w)==c['raw'] for key in completions)
        assert independent_candidate(w,c['raw'],[0,1],['0','1'],c['partial'])==possible
        assert r['status']==('COMPLETE_POSSIBLE' if possible else 'COMPLETE_IMPOSSIBLE')
        if possible:verify_witness(w,c['raw'],[0,1],['0','1'],c['partial'],r)
        else:assert r['bindings'] is None and r['full_completion_count']==0
        N+=1;counts[r['status']]+=1
assert seen==expected and N==162540
s=load('results/E658/v1/QUALIFICATION/summary.json');assert s['all_complete'] and s['fixtures']==12 and s['candidate_questions']==N
dump(Path('results/E658/v1/QUALIFICATION/independent_qualification_audit.json'),dict(all_complete=True,status='pass_all_binary_full_key_enumerations',fixtures=12,candidate_questions=N,counts=dict(counts),no_producer_import=True));print(dict(audited=N,counts=dict(counts)))

