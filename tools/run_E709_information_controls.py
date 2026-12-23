from pathlib import Path
from itertools import product,permutations
from collections import Counter
import sys,json,gzip,random,time,math,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.boundary_information import information_decomposition,word_order_signatures
for stage in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E709_'+stage+'.json')['bindings'])
cfg=load('data/metadata/E709_preregistration.json');suite=unittest.defaultTestLoader.discover('tests',pattern='test_boundary_information.py');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful()
out=Path('results/E709/v1');out.mkdir(parents=True,exist_ok=False);started=time.monotonic();rawbytes=0
def emit(f,record):
    global rawbytes
    b=(json.dumps(record,ensure_ascii=False,sort_keys=True)+'\n').encode('utf8')
    if time.monotonic()-started>cfg['phase_seconds'] or rawbytes+len(b)>cfg['output_byte_cap']:raise RuntimeError('Registered operational cap; partial artifacts preserved')
    f.write(b);f.flush();rawbytes+=len(b)
questions=0
with gzip.GzipFile(filename=str(out/'count_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for cells in product(range(4),repeat=4):
        if not any(cells):continue
        counts=[list(cells[:2]),list(cells[2:])]
        for C in product(range(2),repeat=2):
            for D in product(range(2),repeat=2):
                emit(f,dict(case=questions,kind='EXHAUSTIVE_2X2',counts=counts,C=list(C),D=list(D),result=information_decomposition(counts,C,D)));questions+=1
    rng=random.Random(709)
    for i in range(512):
        r=rng.randint(2,5);c=rng.randint(2,5);counts=[[rng.randint(0,9) for _ in range(c)] for _ in range(r)]
        if not any(n for row in counts for n in row):counts[0][0]=1
        C=[rng.randrange(3) for _ in range(r)];D=[rng.randrange(3) for _ in range(c)];emit(f,dict(case=questions,kind='SEEDED',counts=counts,C=C,D=D,result=information_decomposition(counts,C,D)));questions+=1
assert questions==4592
wordcases=[];wordrecords=0;rng=random.Random(709)
with gzip.GzipFile(filename=str(out/'word_permutations.jsonl.gz'),mode='xb',mtime=0) as f:
    for ci in range(32):
        alphabet='ABCD'[:rng.randint(1,4)];words=[''.join(rng.choice(alphabet) for _ in range(rng.randint(1,5))) for _ in range(rng.randint(3,7))];base=word_order_signatures(words);invariants={k:v for k,v in base.items() if not k.startswith('boundary_')};orders=sorted(set(permutations(words)));wordcases.append(dict(case=ci,words=words,invariants=invariants,distinct_permutations=len(orders)))
        for pi,order in enumerate(orders):
            r=word_order_signatures(order);assert all(r[k]==v for k,v in invariants.items());emit(f,dict(case=ci,permutation=pi,words=list(order),boundary_pairs=r['boundary_pairs'],boundary_mi=r['boundary_mi']));wordrecords+=1
dump(out/'word_cases.json',wordcases)
examples=[]
for name,counts,C,D in [('MIXED_C_TO_Y',[[1,0],[1,0],[0,1],[0,1]],[0,0,1,1],[0,0]),('MIXED_X_TO_D',[[1,1,0,0],[0,0,1,1]],[0,0],[0,0,1,1]),('PURE_WITHIN',[[int(i==j) for j in range(4)] for i in range(4)],[0,0,1,1],[0,0,1,1]),('IID_POPULATION',[[1,1],[1,1]],[0,1],[0,1]),('POSSIBLE_FINITE_SAMPLE',[[1,0],[0,1]],[0,1],[0,1])]:examples.append(dict(name=name,counts=counts,C=C,D=D,result=information_decomposition(counts,C,D)))
dump(out/'closed_form_examples.json',examples);dump(out/'fixed_word_counterexample.json',[dict(words=w,result=word_order_signatures(w)) for w in [['ax','by','az'],['by','ax','az']]])
dump(out/'run_receipt.json',dict(fixtures=test.testsRun,count_questions=questions,word_cases=32,word_permutations=wordrecords,raw_jsonl_bytes=rawbytes,seconds=time.monotonic()-started,all_requested_cases_completed=True,no_actual_source_or_native_input=True));print(load(out/'run_receipt.json'))
