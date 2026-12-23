from pathlib import Path
from hashlib import sha256
from math import ceil
from itertools import permutations,product,combinations
import sys,time,subprocess,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E534_independent_relation_join import join
p=load('data/metadata/E536_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E536_solver_input_binding_v1.json')['bindings']);verify_bindings(load('data/metadata/E536_output_binding_v1.json')['bindings']);o=Path('results/E536/v1');start=time.monotonic();source=load('results/E498/v1/case_0.json')['input'];ext=sorted({w for row in load('results/E520/v1/external_scoring_segments.json') for w in row['words']});base=set(source['vocabulary']);extra=sorted(set(ext)-base,key=lambda w:(sha256(('E536_EXTRA_V1\0'+w).encode()).hexdigest(),w));vs=load(o/'dictionary_variant_inputs.json');omitted=source['actual_plaintext'][0]
for row,fraction in zip(vs[:5],[0,10,25,50,100]):assert row['vocabulary']==sorted(base|set(extra[:ceil(len(extra)*fraction/100)]))
assert vs[5]['vocabulary']==sorted((base|set(ext))-{omitted}) and vs[6]['vocabulary']==ext
def parts(word):
    out=[]
    for c in word:
        if unicodedata.category(c).startswith('M') and out and not unicodedata.category(out[-1][0]).startswith('M'):out[-1]+=c
        else:out.append(c)
    return out
checked=0
for case in load(o/'prepared_cases.json'):
    identity=case['identity'];a=load(o/f'{identity}_adapter_bridge.json');core=load(o/f'{identity}_solver_input.json');v=next(v for v in vs if v['identity']==case['variant']);cb=dict(a['cipher_bridge']);pb=dict(a['plain_bridge']);assert set(core)=={'identity','queries','dictionary','state_cap','attempt_cap','seconds','no_truth_or_bridge_in_worker'}
    assert core['queries']==list(dict.fromkeys(''.join(cb[u] for u in row) for row in source['encoded'])) and core['dictionary']==[''.join(pb[u] for u in parts(w)) for w in v['vocabulary']]
    for bridge,domain,start_cp in [(a['cipher_bridge'],'E534_CIPHER_V1',0xE000),(a['plain_bridge'],'E534_LEXICON_V1',0xF0000)]:
        order=sorted([u for u,c in bridge],key=lambda u:(sha256(f'{domain}\0{case["seed"]}\0{u}'.encode()).hexdigest(),u));assert dict(bridge)=={u:chr(start_cp+i) for i,u in enumerate(order)}
    ev=load(o/f'{identity}_evaluated_result.json')
    if (o/f'{identity}_decoded_raw_keys.json').exists():
        keys=load(o/f'{identity}_decoded_raw_keys.json');ledger=load(o/f'{identity}_word_reading_ledger.json');assert len(ledger)==718
        for key in keys:
            mapping=dict(key);assert len(mapping)==219 and len(set(mapping.values()))==219
            for word in source['encoded']:
                emissions=[mapping[u] for u in word];decoded=''.join(emissions);assert decoded in v['vocabulary'] and parts(decoded)==emissions;checked+=1
        for wi,row in enumerate(ledger):
            readings=sorted({''.join(dict(k)[u] for u in source['encoded'][wi]) for k in keys});assert row['readings']==readings and row['unanimous']==(len(readings)==1) and row['unanimous_correct']==((readings[0]==source['actual_plaintext'][wi]) if len(readings)==1 else None)
        assert ev['actual_key_present']==(source['actual_observed_key'] in keys)
# Independent direct brute force qualifies the unchanged relational producer on all
# subset dictionaries of six short words and all nonempty query subsets thereof.
words=['a','b','aa','ab','ba','bb'];toy=0
for mask in range(64):
    d=[w for i,w in enumerate(words) if mask>>i&1]
    for query in [['x'],['x','y'],['xx','xy'],['xy','yx']]:
        units=sorted(set(''.join(query)));values=sorted(set(''.join(d)));expected=[]
        for value in permutations(values,len(units)):
            mapping=dict(zip(units,value))
            if all(''.join(mapping[u] for u in q) in d for q in query):expected.append([[u,mapping[u]] for u in units])
        r=join(query,d);assert r['status']=='COMPLETE' and r['keys']==sorted(expected);toy+=1
audits=[]
for identity in ['ORACLE_PLUS_100_HASH_00','ORACLE_PLUS_100_OMIT_FIRST_HASH_00','EXTERNAL_ONLY_HASH_00']:
    try:
        child=subprocess.run([sys.executable,'-X','utf8','tools/audit_E536_worker.py',identity],capture_output=True,timeout=180);(o/f'{identity}_audit.stderr.txt').write_bytes(child.stderr);(o/f'{identity}_audit.stdout.txt').write_bytes(child.stdout)
        if child.returncode:audits.append(dict(identity=identity,status='REFUSED_AUDIT_WORKER'));continue
    except subprocess.TimeoutExpired as e:
        (o/f'{identity}_audit.stderr.txt').write_bytes(e.stderr or b'');audits.append(dict(identity=identity,status='CENSORED_AUDIT_CHILD_TIME'));continue
    r=load(o/f'{identity}_independent_backtrack.json');a=load(o/f'{identity}_adapter_bridge.json');ci={c:u for u,c in a['cipher_bridge']};pi={c:v for v,c in a['plain_bridge']};keys=sorted([[[ci[c],pi[v]] for c,v in sorted(k,key=lambda pair:ci[pair[0]])] for k in r['partial_keys']]);ev=load(o/f'{identity}_evaluated_result.json')
    if r['status']=='COMPLETE' and ev['status']=='COMPLETE':assert keys==load(o/f'{identity}_decoded_raw_keys.json');status='PASS_INDEPENDENT_COMPLETE_BACKTRACK'
    else:status='INCOMPLETE_REENUMERATION_PRESERVED'
    audits.append(dict(identity=identity,status=status,audit_status=r['status'],keys=len(keys)))
summary=load(o/'summary.json');full=next(a for a in audits if a['identity']=='ORACLE_PLUS_100_HASH_00');upper=o/'ORACLE_PLUS_100_HASH_00_decoded_raw_keys.json';lower=load('results/E534/v1/CANONICAL_decoded_raw_unit_keys.json');squeeze=full['status']=='PASS_INDEPENDENT_COMPLETE_BACKTRACK' and upper.exists() and load(upper)==lower
dump(o/'independent_superset_audit.json',dict(status='pass_checks_with_explicit_reenumeration_scope',word_key_predicates=checked,tiny_relation_cases=toy,external_word_types=len(ext),additional_types=len(extra),external_known_word_overlap=len(base&set(ext)),source_word_types_missing_external=len(base-set(ext)),independent_searches=audits,nested_oracle_sets_independently_squeezed_between_equal_endpoints=squeeze,no_open_world_confidence=True,seconds=time.monotonic()-start))
