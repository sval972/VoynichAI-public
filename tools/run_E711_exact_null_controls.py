from pathlib import Path
from itertools import product
from collections import Counter
import sys,gzip,json,time,random,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.word_inventory_null import permutation_moments,category_score,combine_independent_moments,encode_moments
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E711_'+n+'.json')['bindings'])
cfg=load('data/metadata/E711_preregistration.json');suite=unittest.defaultTestLoader.discover('tests',pattern='test_word_inventory_null.py');tests=unittest.TextTestRunner().run(suite);assert tests.wasSuccessful();out=Path('results/E711/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();rawbytes=0;modes=[None,(0,0),(0,1),(1,0),(1,1)]
def emit(f,r):
    global rawbytes
    b=(json.dumps(r,sort_keys=True)+'\n').encode('utf8')
    if time.monotonic()-start>cfg['phase_seconds'] or rawbytes+len(b)>cfg['output_byte_cap']:raise RuntimeError('Registered cap; partial records preserved')
    f.write(b);f.flush();rawbytes+=len(b)
histograms={};orders=0
with gzip.GzipFile(filename=str(out/'all_category_orders.jsonl.gz'),mode='xb',mtime=0) as f:
    for length in range(9):
        for seq in product(range(4),repeat=length):
            counts=tuple(seq.count(c) for c in range(4));h=histograms.setdefault(counts,[Counter() for _ in modes]);scores=[category_score(seq,m) for m in modes]
            for hist,s in zip(h,scores):hist[s]+=1
            emit(f,dict(sequence=list(seq),counts=list(counts),scores=scores));orders+=1
assert len(histograms)==495 and orders==87381;questions=0
with gzip.GzipFile(filename=str(out/'moment_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for counts,hs in sorted(histograms.items(),key=lambda item:(sum(item[0]),item[0])):
        for mode,hist in zip(modes,hs):emit(f,dict(case=questions,kind='EXHAUSTIVE',counts=list(counts),endpoints=mode,moments=encode_moments(permutation_moments(counts,mode)),histogram=[[t,n] for t,n in sorted(hist.items())]));questions+=1
    rng=random.Random(711)
    for ci in range(512):
        seq=[rng.randrange(4) for _ in range(rng.randint(9,128))];counts=[seq.count(c) for c in range(4)]
        for mode in modes:emit(f,dict(case=questions,kind='SEEDED_LONG',counts=counts,endpoints=mode,moments=encode_moments(permutation_moments(counts,mode))));questions+=1
assert questions==5035;rng=random.Random(711);compound=[]
for ci in range(32):
    blocks=[];mom=[]
    for j in range(rng.randint(1,5)):
        seq=[rng.randrange(4) for _ in range(rng.randint(0,6))];counts=[seq.count(c) for c in range(4)];mode=modes[rng.randrange(5)];blocks.append(dict(counts=counts,endpoints=mode));mom.append(permutation_moments(counts,mode))
    compound.append(dict(case=ci,blocks=blocks,moments=encode_moments(combine_independent_moments(mom))))
dump(out/'compound_groups.json',compound);dump(out/'run_receipt.json',dict(fixtures=tests.testsRun,exhaustive_countvectors=495,exhaustive_orders=orders,moment_questions=questions,compound_groups=32,raw_jsonl_bytes=rawbytes,seconds=time.monotonic()-start,all_requested_cases_completed=True,no_native_or_external_source_input=True));print(load(out/'run_receipt.json'))
