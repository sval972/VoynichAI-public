from pathlib import Path
import sys,itertools,random,time,collections,unittest,io
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_pattern_support import compile_tables,PatternCache
from src.statistics.word_identity_filter import restrict_word_identities
from src.statistics.finite_support_table_refutation_decision import decide_tables
for n in ['preregistration','qualification_code_freeze']:verify_bindings(load('data/metadata/E650_'+n+'.json')['bindings'])
out=Path('results/E650/v1/QUALIFICATION');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir();start=time.monotonic();rng=random.Random(650);paths=[];batch=[];counts=collections.Counter();comparisons=0
stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(['tests.test_word_identity_filter','tests.test_finite_support_refutations','tests.test_E640_deep_refutations']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful()
alphabet=['a','b'];domain=['a','b','aa','ab','ba','bb'];raws=[''.join(p) for n in range(1,7) for p in itertools.product(alphabet,repeat=n)];cache=PatternCache();ncase=nquery=0
for M in [1,2,3]:
    units=list(range(M));allwords=[list(p) for n in range(1,4) for p in itertools.product(units,repeat=n)];keys=[dict(zip(units,v)) for v in itertools.permutations(domain,M)]
    for lexid in range(8):
        words=rng.sample(allwords,rng.randint(1,min(6,len(allwords))))
        for oi in range(32):
            if oi>=16:
                teacher=rng.choice(keys);groups=[]
                for gi in range(2):
                    w=rng.choice(words);raw=''.join(teacher[u] for u in w);groups.append(list(dict.fromkeys([raw,rng.choice(raws)])))
            else:groups=[rng.sample(raws,0 if oi==0 else 1+(oi+gi)%2) for gi in range(2)]
            spec=dict(unit_inventory=units,atom_alphabet=alphabet,plaintext_words=words,observed_option_groups=groups,max_codeword_length=2)
            comp=compile_tables(spec,cache);assert comp['status']=='COMPLETE';queries=[]
            for anchors in [[],[[0,0]],[[0,len(words)-1]],[[0,0],[1,len(words)-1]]]:
                f=restrict_word_identities(comp['tables'],anchors,len(words));hints=dict(anchors);valid=[]
                for key in keys:
                    direct=all(any(''.join(key[u] for u in words[wi]) in opts for wi in ([hints[gi]] if gi in hints else range(len(words)))) for gi,opts in enumerate(groups))
                    tabular=all(any(all(key[u]==v for u,v in row) for row in g) for g in f['groups']);assert direct==tabular
                    if direct:valid.append(key)
                    comparisons+=1
                r=decide_tables(units,alphabet,f['groups'],max_codeword_length=2,max_seconds=15);expected='POSSIBLE' if valid else 'IMPOSSIBLE';assert r['status']==expected;counts[expected]+=1;nquery+=1
                queries.append(dict(anchors=anchors,restricted=f,result=r,valid_full_keys=len(valid)))
            batch.append(dict(case_id=f'M{M}_L{lexid}_O{oi:02}',spec=spec,compilation=comp,queries=queries));ncase+=1
            if len(batch)>=64:
                p=out/'batches'/f'batch_{len(paths):03}.jsonl.gz';savegz(p,batch);batch.clear();paths.append(p.as_posix());print(dict(cases=ncase,queries=nquery),flush=True)
            assert time.monotonic()-start<1200
assert not batch and ncase==768 and nquery==3072 and comparisons==159744
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',cases=ncase,queries=nquery,counts=dict(counts),full_key_query_comparisons=comparisons,batches=paths,fixtures=tr.testsRun,no_native_data=True,seconds=time.monotonic()-start))
