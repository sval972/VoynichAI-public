from pathlib import Path
from collections import Counter
from itertools import product
from hashlib import sha256
import ast,gzip,json,sys,random,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E710_independent_oracles import partition_tokenizer,independent_metrics,independent_shape,independent_gates
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E710_'+n+'.json')['bindings'])
check_guard('E710_ISOLATED_SYNTHETIC_FUNCTIONS');cfg=load('data/metadata/E710_preregistration.json');tol=cfg['mi_tolerance'];stol=cfg['shape_tolerance'];out=Path('results/E710/v1');receipt=load(out/'run_receipt.json');assert receipt['fixtures']==20 and receipt['all_requested_cases_completed'] and receipt['raw_jsonl_bytes']<=cfg['output_byte_cap']
assert not receipt['foreign_modules_imported'] and not receipt['foreign_top_level_statements_executed'] and not receipt['native_data_used'] and receipt['foreign_function_file_io_memory_only']
defs=load('data/metadata/E710_selected_definitions.json')['definitions'];assert len(defs)==10
for r in defs:
    body=Path('data/raw/external_methods/LR092/files')/r['file']/'body.bin';b=body.read_bytes();s=b.decode('utf8');node=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name==r['function']);assert sha256(b).hexdigest()==r['source_sha256'] and sha256(ast.get_source_segment(s,node).encode('utf8')).hexdigest()==r['definition_sha256']
def records(name):
    with gzip.open(out/(name+'_questions.jsonl.gz'),'rt',encoding='utf8') as f:
        for line in f:yield json.loads(line)
token_count=unknown=0;rng=random.Random(710);pool=[''.join(p) for n in [1,2,3] for p in product('UVW',repeat=n)]
for i,r in enumerate(records('tokenizer')):
    inv=rng.sample(pool,rng.randint(1,8));word=''.join(rng.choice('UVWX') for _ in range(rng.randint(1,12)));assert r['case']==i and r['inventory']==inv and r['word']==word and r['tokens']==partition_tokenizer(inv,word);assert ''.join(r['tokens'])==word and r['undeclared_tokens']==[t for t in r['tokens'] if t not in inv];unknown+=bool(r['undeclared_tokens']);token_count+=1
assert token_count==512;rng=random.Random(710);metric_count=0;maxmi=maxes=0.0
for i,r in enumerate(records('metric')):
    alphabet='UVWX'[:rng.randint(1,4)];sents=[[[rng.choice(alphabet) for _ in range(rng.randint(1,5))] for _ in range(rng.randint(2,6))] for _ in range(rng.randint(1,3))];assert r['case']==i and r['sentences']==sents;v=independent_metrics(sents);assert r['bilateral']==v['bilateral'] and abs(r['mi']-v['mi'])<=tol and abs(r['es_pct']-v['es_pct'])<=tol;maxmi=max(maxmi,abs(r['mi']-v['mi']));maxes=max(maxes,abs(r['es_pct']-v['es_pct']));metric_count+=1
assert metric_count==512;shape_count=constant=near=0;maxr2=maxcv=0.0;shapes=Counter()
for expected,r in zip(product(range(1,13),repeat=3),records('shape'),strict=True):
    assert r['case']==shape_count and r['frequencies']==list(expected);v=independent_shape(expected);assert math.isfinite(r['r2']) and abs(r['cv']-v['cv'])<=stol;maxcv=max(maxcv,abs(r['cv']-v['cv']));shapes[r['shape']]+=1
    if v['constant']:constant+=1;assert abs(r['cv'])<=stol and r['shape']=='Plateau'
    else:
        err=abs(r['r2']-v['r2']);assert err<=stol;maxr2=max(maxr2,err);boundary=min(abs(v['r2']-.85),abs(v['cv']-.8),abs(v['cv']-.5))<=stol
        if boundary:near+=1
        else:assert r['shape']==v['shape']
    shape_count+=1
assert shape_count==1728;gate_count=0;different=verdict_different=main_pass=verifier_pass=0;sig_differences=Counter()
expected_inputs=[]
for rs,rb in product(['Zipfian','Plateau'],[0,1]):
    ref=dict(es_pct=65,mi_orig=.25,shape=rs,bilat_full=rb)
    for es,mi,s,frac,full in product([49,50,65,80,81],[.0625,.125,.25,.5,1.0],['Zipfian','Intermediate','Plateau','insufficient'],[0,.5,1],[0,1]):expected_inputs.append((dict(ref),dict(es_pct_mean=es,mi_orig_mean=mi,shape=s,bilat_frac=frac),full))
for i,(r,(ref,agg,full)) in enumerate(zip(records('gate'),expected_inputs,strict=True)):
    assert r['case']==i and r['reference']==ref and r['aggregate']==agg and r['full_bilateral']==full;a,b=independent_gates(agg,full,ref);assert r['main_checks']==a and r['verifier_checks']==b and r['main_passed_count']==sum(a.values());different+=a!=b;verdict_different+=all(a.values())!=all(b.values());main_pass+=all(a.values());verifier_pass+=all(b.values());sig_differences.update(k for k in a if a[k]!=b[k]);gate_count+=1
assert gate_count==2400
fixed=load(out/'fixed_behavior_examples.json');assert len(fixed)==9
for r in fixed:
    if r['kind']=='BILATERAL_THRESHOLD':assert r['result']==([0,0] if r['repetitions']==99 else [1,1])
    elif r['kind']=='FALLBACK':assert r['tokens']==partition_tokenizer(r['inventory'],r['word'])
    elif r['kind']=='PARSER':
        wanted=['abcdef','ghijkl'] if '?' in r['text'] else ['abcd','efgh','ijkl'];assert r['parsed']=={'f999r':[wanted]} and r['folios']==['f999r'] and r['open_calls']==[{'path':'synthetic_tagged_input','mode':'r'}]
    elif r['kind']=='CACHE':
        assert len(r['requests'])==2 and r['requests'][0]['requested_source']!=r['requests'][1]['requested_source'] and all(q['value']==r['synthetic_cache'] for q in r['requests']);assert r['open_calls']==[{'path':'synthetic_cache.json','mode':'r'}]*2 and all(p=='synthetic_cache.json' for p in r['exists_calls'])
    else:raise AssertionError('Unknown fixed example')
summary=dict(all_complete=True,fixtures=20,selected_definitions=10,tokenizer_cases=512,cases_with_undeclared_fallback=unknown,metric_cases=512,maximum_mi_difference=maxmi,maximum_end_start_difference=maxes,shape_cases=1728,constant_frequency_r2_not_identifiable=constant,near_threshold_cases_not_class_decisive=near,shape_counts=dict(shapes),maximum_nondegenerate_r2_difference=maxr2,maximum_cv_difference=maxcv,gate_cases=2400,gate_check_sets_differ=different,gate_whole_verdicts_differ=verdict_different,main_all_pass=main_pass,verifier_all_pass=verifier_pass,component_differences=dict(sig_differences),fixed_examples=9,actual_function_file_io_memory_only=True,no_foreign_module_or_native_input=True,no_historical_paper_result_reproduced=True)
dump(out/'independent_audit.json',summary);print(summary)
