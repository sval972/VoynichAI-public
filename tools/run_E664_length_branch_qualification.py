from pathlib import Path
import sys,itertools,random
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.forced_dictionary_extension import extend_dictionary
from tools.E664_independent_trace import verify_extension
for n in ['preregistration','qualification_code_freeze','preparation_code_freeze','length_branch_code_freeze']:verify_bindings(load('data/metadata/E664_'+n+'.json')['bindings'])
out=Path('results/E664/v1/LENGTH_BRANCH_QUALIFICATION');out.mkdir(exist_ok=False)
fixture=extend_dictionary([[0,0]],['abbbabbb'],[0,1],['a','b'],4,[])
assert fixture['status']=='COMPLETE_WITNESS' and dict(fixture['final_bindings'])[0]=='abbb'
verify_extension([[0,0]],['abbbabbb'],[0,1],['a','b'],4,[],fixture)
dump(out/'long_repeated_code_fixture.json',fixture)
pool=[''.join(v) for n in range(1,9) for v in itertools.product('ab',repeat=n)];constraints=[[0],[1],[0,1],[0,0]];rows=[]
for L,seed in [(1,664104),(4,664404)]:
    rng=random.Random(seed);domain=[''.join(v) for n in range(1,L+1) for v in itertools.product('ab',repeat=n)];keys=list(itertools.permutations(domain,2))
    for i in range(512):
        a,b=rng.choice(keys);teacher={0:a,1:b};mask=rng.randrange(4);partial=[[u,teacher[u]] for u in [0,1] if mask&(1<<u)];wm=rng.randrange(16);words=[w for j,w in enumerate(constraints) if wm&(1<<j)];dictionary=set(rng.sample(pool,rng.randrange(21)))
        if i%2==0:dictionary.update(''.join(teacher[u] for u in w) for w in words)
        lex=sorted(dictionary);r=extend_dictionary(words,lex,[0,1],['a','b'],L,partial)
        rows.append(dict(case_id=f'L{L}_{i:03}',L=L,seed=partial,words=words,dictionary=lex,result=r))
savegz(out/'all_cases.jsonl.gz',rows);dump(out/'summary.json',dict(all_complete=True,cases=1024,long_repeat_fixture=True));print(dict(cases=1024))

