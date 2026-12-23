from pathlib import Path
import sys,time,unittest,io,itertools,random,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_pattern_support import PatternCache,compile_tables
p=load('data/metadata/E624_preregistration.json');verify_bindings(p['bindings'])
out=Path('results/E624/v1');out.mkdir(parents=True,exist_ok=False);(out/'batches').mkdir()
start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful()
cache=PatternCache();batch=[];paths=[];counts=collections.Counter();n=0
def flush():
    if not batch:return
    path=out/'batches'/('batch_'+str(len(paths)).zfill(3)+'.jsonl.gz');savegz(path,batch);paths.append(path.as_posix());batch.clear();dump(out/'progress.json',dict(processed=n,classes=len(cache.entries),counts=dict(counts),seconds=time.monotonic()-start));print(dict(processed=n,classes=len(cache.entries)),flush=True)
def cases():
    for m in load('results/E598/v1/models.json'):yield dict(case_id=m['model_id'],kind='E598_FULL_FAMILY',spec=m['spec'])
    rng=random.Random(624)
    for i in range(5000):
        A=[3,59,242][i%3];M=[3,8,27,37][(i//3)%4];L=1 if i%4==0 else 2;atoms=[chr(0xe100+j) for j in range(A)];length=rng.randint(1,8);word=[rng.randrange(min(M,8)) for _ in range(length)];us=sorted(set(word));pool=[''.join(x) for l in range(1,L+1) for x in itertools.product(atoms[:6],repeat=l)]
        if len(pool)>=len(us):
            k=dict(zip(us,rng.sample(pool,len(us))));raw=''.join(k[u] for u in word)
        else:raw=atoms[0]*length
        if i%5==0:raw=raw[:-1]+atoms[-1]
        s=dict(unit_inventory=list(range(M)),atom_alphabet=atoms,max_codeword_length=L,plaintext_words=[word],observed_option_groups=[[raw]])
        yield dict(case_id='S'+str(i).zfill(4),kind='SOURCE_FREE_SCALE',spec=s)
for case in cases():
    if time.monotonic()-start>=p['max_seconds'] or Path(p['stop_marker']).exists():break
    r=compile_tables(case['spec'],cache);case['result']=r;batch.append(case);counts[r['status']]+=1;n+=1
    if len(batch)>=500:flush()
flush();assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<p['max_artifact_bytes']
dump(out/'canonical_patterns.json', [dict(word_pattern=list(k[0]),raw_pattern=list(k[1]),L=k[2],result=v) for k,v in cache.entries.items()])
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION' if n==13696 else 'CENSORED',processed=n,counts=dict(counts),fixtures=tr.testsRun,canonical_patterns=len(cache.entries),cache_hits=cache.hits,batches=paths,seconds=time.monotonic()-start,no_native_search=True))
