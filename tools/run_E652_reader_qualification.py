from pathlib import Path
import sys,itertools,random,unittest,io,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.fixed_key_word_readings import fixed_key_readings
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E652_'+n+'.json')['bindings'])
out=Path('results/E652/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_fixed_key_word_readings'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==10
rng=random.Random(652);domain=['a','b','aa','ab','ba','bb'];words0=[list(w) for n in range(1,4) for w in itertools.product([0,1],repeat=n)];raws=[''.join(w) for n in range(1,7) for w in itertools.product(['a','b'],repeat=n)];keys=[[[0,v[0]],[1,v[1]]] for v in itertools.permutations(domain,2)];N=Q=0;paths=[];batch=[];start=time.monotonic()
for lexid in range(8):
    words=rng.sample(words0,rng.randint(1,6))
    for oi in range(16):
        if oi>=8:
            key=dict(rng.choice(keys));groups=[list(dict.fromkeys([''.join(key[u] for u in rng.choice(words)),rng.choice(raws)])) for gi in range(2)]
        else:groups=[rng.sample(raws,0 if oi==0 else 1+(oi+gi)%2) for gi in range(2)]
        spec=dict(unit_inventory=[0,1],atom_alphabet=['a','b'],plaintext_words=words,observed_option_groups=groups,max_codeword_length=2);queries=[]
        for key in keys:
            for hints in [[],[[0,0]],[[0,len(words)-1]],[[0,0],[1,len(words)-1]]]:
                r=fixed_key_readings(spec,key,hints);queries.append(dict(full_key=key,hints=hints,result=r));Q+=1
        batch.append(dict(case_id=f'L{lexid}_O{oi:02}',spec=spec,queries=queries));N+=1
        if len(batch)==16:
            path=out/'batches'/f'batch_{len(paths):03}.jsonl.gz';savegz(path,batch);batch.clear();paths.append(path.as_posix())
        assert time.monotonic()-start<600
assert N==128 and Q==15360 and not batch
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',models=N,questions=Q,fixtures=10,batches=paths,seconds=time.monotonic()-start));print(dict(models=N,questions=Q))
