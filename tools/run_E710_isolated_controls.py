from pathlib import Path
from itertools import product
from datetime import datetime,timezone
import sys,json,gzip,time,random,unittest,platform
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.pinned_boundary_functions import PinnedBoundaryHarness,np
for n in ['preregistration','code_freeze']:verify_bindings(load('data/metadata/E710_'+n+'.json')['bindings'])
cfg=load('data/metadata/E710_preregistration.json');defs=load('data/metadata/E710_selected_definitions.json')['definitions'];h=PinnedBoundaryHarness('data/raw/external_methods/LR092/files',defs);suite=unittest.defaultTestLoader.discover('tests',pattern='test_pinned_boundary_functions.py');test=unittest.TextTestRunner().run(suite);assert test.wasSuccessful()
out=Path('results/E710/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();rawbytes=0;counts={}
def emit(f,r):
    global rawbytes
    b=(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n').encode('utf8')
    if time.monotonic()-start>cfg['phase_seconds'] or rawbytes+len(b)>cfg['output_byte_cap']:raise RuntimeError('Registered cap; partial outputs retained')
    f.write(b);f.flush();rawbytes+=len(b)
rng=random.Random(710);pool=[''.join(p) for n in [1,2,3] for p in product('UVW',repeat=n)]
with gzip.GzipFile(filename=str(out/'tokenizer_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for i in range(512):
        inv=rng.sample(pool,rng.randint(1,8));word=''.join(rng.choice('UVWX') for _ in range(rng.randint(1,12)));tokens=h.tokenizer(inv)(word);emit(f,dict(case=i,inventory=inv,word=word,tokens=tokens,undeclared_tokens=[t for t in tokens if t not in inv]))
counts['tokenizer']=512;rng=random.Random(710)
with gzip.GzipFile(filename=str(out/'metric_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for i in range(512):
        alphabet='UVWX'[:rng.randint(1,4)];sentences=[[[rng.choice(alphabet) for _ in range(rng.randint(1,5))] for _ in range(rng.randint(2,6))] for _ in range(rng.randint(1,3))];emit(f,dict(case=i,sentences=sentences,es_pct=h.analysis['end_start_pct_fast'](sentences),bilateral=list(h.analysis['bilateral_extremity_fast'](sentences)),mi=h.analysis['_boundary_mi'](sentences)))
counts['metrics']=512
with gzip.GzipFile(filename=str(out/'shape_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for i,frequencies in enumerate(product(range(1,13),repeat=3)):
        sentences=[[[g] for g,n in zip('UVW',frequencies) for _ in range(n)]];r2,cv,shape=h.analysis['zipfian_boundary_test_fast'](sentences);emit(f,dict(case=i,frequencies=list(frequencies),r2=float(r2),cv=float(cv),shape=shape))
counts['shape']=1728;gates=0
with gzip.GzipFile(filename=str(out/'gate_questions.jsonl.gz'),mode='xb',mtime=0) as f:
    for refshape,refbilat in product(['Zipfian','Plateau'],[0,1]):
        ref=dict(es_pct=65,mi_orig=.25,shape=refshape,bilat_full=refbilat)
        for es,mi,shape,frac,full in product([49,50,65,80,81],[.0625,.125,.25,.5,1.0],['Zipfian','Intermediate','Plateau','insufficient'],[0,.5,1],[0,1]):
            agg=dict(es_pct_mean=es,mi_orig_mean=mi,shape=shape,bilat_frac=frac);a,n=h.analysis['joint_profile_match'](agg,ref);b,reasons=h.verifier['compute_adaptive_checks'](agg,full,ref);emit(f,dict(case=gates,reference=ref,aggregate=agg,full_bilateral=full,main_checks=a,main_passed_count=n,verifier_checks=b,verifier_reasons=reasons));gates+=1
assert gates==2400;counts['gates']=gates
fixed=[]
for n in [99,100,101]:fixed.append(dict(kind='BILATERAL_THRESHOLD',repetitions=n,result=list(h.analysis['bilateral_extremity_fast']([[['U','V']]*n]))))
for word in ['UXV','UV']:fixed.append(dict(kind='FALLBACK',inventory=['UV'],word=word,tokens=h.tokenizer(['UV'])(word)))
for text in ['<f999r>\n<f999r.P.1;Q> abc?def ghi,jkl x\n','<f999r>\n<f999r.P.1;Q> ab*cd ef!gh ij=kl a b\n']:
    h.memory.clear();h.opens.clear();h.memory['synthetic_tagged_input']=text;r,folios=h.analysis['parse_manuscript']('synthetic_tagged_input');fixed.append(dict(kind='PARSER',text=text,parsed=r,folios=sorted(folios),open_calls=list(h.opens)))
cache={'A':{'bilat_full':1,'synthetic_marker':'fixture'},'B':{'synthetic_marker':'fixture'}}
for path in ['signatures_v27.py','verifier.py']:
    h.memory.clear();h.opens.clear();h.exists.clear();h.memory['synthetic_cache.json']=json.dumps(cache);results=[]
    for idx,(chunks,shuffles) in enumerate([(3,1),(9,7)]):
        requested='synthetic_source_'+str(idx);fn=h.env[path]['load_or_calibrate'];value=fn(requested,(lambda w:list(w)) if idx==0 else (lambda w:[w]),chunks,shuffles) if path=='signatures_v27.py' else fn(requested,chunks,shuffles);results.append(dict(requested_source=requested,chunks=chunks,shuffles=shuffles,value=value))
    fixed.append(dict(kind='CACHE',source_function_file=path,synthetic_cache=cache,requests=results,open_calls=list(h.opens),exists_calls=list(h.exists)))
dump(out/'fixed_behavior_examples.json',fixed);dump(out/'run_receipt.json',dict(utc=datetime.now(timezone.utc).isoformat(),fixtures=test.testsRun,question_counts=counts,selected_foreign_definitions=len(defs),all_requested_cases_completed=True,raw_jsonl_bytes=rawbytes,seconds=time.monotonic()-start,python_version=platform.python_version(),numpy_version=np.__version__,numpy_path=np.__file__,foreign_modules_imported=False,foreign_top_level_statements_executed=False,native_data_used=False,foreign_function_file_io_memory_only=True,missing_dependency_installed=False));print(load(out/'run_receipt.json'))
