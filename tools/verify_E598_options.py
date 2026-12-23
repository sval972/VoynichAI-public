from pathlib import Path
import sys,itertools,gzip,json,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E598_preregistration.json','data/metadata/E598_input_freeze.json','data/metadata/E598_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E598_SOURCEFREE_OPTION_DECISIONS');p=load('data/metadata/E598_preregistration.json');out=Path('results/E598/v1');start=time.monotonic();models=load(out/'models.json');summary=load(out/'summary.json');profiles=dict(BASIC=[[0],[1],[2]],UNUSED=[[0],[1],[2],[0,1],[0,2],[1,0],[0,0,0]],REPEATS=[[0],[1],[2],[0,0],[0,1],[1,0],[0,0,0]],SUBSET=[[0],[0,1],[1,2],[0,0]]);assert profiles==load(out/'profiles.json');raws=['0','1','00','01','10','11'];subsets=[[raw for i,raw in enumerate(raws) if mask>>i&1] for mask in range(1,64)];configurations=[[g] for g in subsets]+[[a,b] for a,b in itertools.combinations_with_replacement(subsets,2)];expected_models=[];expected_queries=[]
for mode in ['BINARY','PUA_EXTRA']:
    for name,words in profiles.items():
        for i,groups in enumerate(configurations if mode=='BINARY' else configurations[:95]):
            rename={'0':'0','1':'1'} if mode=='BINARY' else {'0':'\ue300','1':'\ue301'};mapped=[[''.join(rename[c] for c in raw) for raw in g] for g in groups];a=list('01') if mode=='BINARY' else ['\ue300','\ue301','\ue302'];mid='M'+str(len(expected_models)).zfill(5);expected_models.append(dict(model_id=mid,mode=mode,profile=name,group_configuration=i,spec=dict(plaintext_words=words,observed_option_groups=mapped,unit_inventory=[0,1,2],atom_alphabet=a,max_codeword_length=2)));union=sorted({raw for g in mapped for raw in g},key=lambda raw:(len(raw),raw));qs=[[]]+[[[word,raw]] for word in words for raw in union]
            for j in range(8):qs.append([[words[j%len(words)],union[j%len(union)]],[words[(j+1)%len(words)] if j<4 else words[j%len(words)],union[(j+2)%len(union)]]])
            for constraints in qs:expected_queries.append(dict(query_id=len(expected_queries),model_id=mid,constraints=constraints))
assert models==expected_models and len(models)==8696
with gzip.open(out/'queries.jsonl.gz','rt',encoding='utf8') as f:assert expected_queries==[json.loads(line) for line in f]
lookup={m['model_id']:m for m in models};families={};extensions={};counts=collections.Counter();positive=0;processed=0;current=None;fitting=[];by_mode={}
for path in summary['decision_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            rec=json.loads(line);q=expected_queries[processed];assert rec['query_id']==processed and rec['model_id']==q['model_id'];m=lookup[q['model_id']];s=m['spec'];D=sum(len(s['atom_alphabet'])**n for n in [1,2]);family_id=(m['mode'],m['profile']);words=sorted(set(map(tuple,s['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in s['observed_option_groups']]
            if family_id not in families:
                values=[''.join(v) for n in [1,2] for v in itertools.product(s['atom_alphabet'],repeat=n)];keys=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(keys)==(120 if m['mode']=='BINARY' else 1320);families[family_id]=[(key,[''.join(key[u] for u in w) for w in words]) for key in keys]
            family=families[family_id];word_index={w:i for i,w in enumerate(words)}
            if current!=m['model_id']:
                current=m['model_id'];fitting=[i for i,(key,encoded) in enumerate(family) if all(set(g)&set(encoded) for g in groups)]
            allowed={i for i in fitting if all(family[i][1][word_index[tuple(w)]]==raw for w,raw in q['constraints'])};r=rec['result'];status=r['status'];counts[status]+=1;by_mode.setdefault(m['mode'],collections.Counter())[status]+=1;assert r['codeword_domain_size']==D and 0<r['time_limit_seconds']<=2
            if status=='UNKNOWN_CENSORED':assert r['witness'] is None and r['stop_reason'] in ['NODE_CAP','STATE_CAP','TIME_CAP']
            else:
                assert status==('POSSIBLE' if allowed else 'IMPOSSIBLE') and r['stop_reason'] is None
                if status=='POSSIBLE':
                    positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]) and all(1<=len(v)<=2 and set(v)<=set(s['atom_alphabet']) for v in key.values());signature=(family_id,tuple(sorted(key.items())))
                    if signature not in extensions:extensions[signature]={i for i,(full,encoded) in enumerate(family) if all(full[u]==v for u,v in key.items())}
                    actual=extensions[signature];assert actual and actual<=allowed and len(actual)==w['full_completion_count']==math.perm(D-len(key),3-len(key));assert w['unassigned_units']==[u for u in [0,1,2] if u not in key];certain=[[[option,i] for option,raw in enumerate(g) for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for g in groups];assert certain==w['certain_option_lexical_witness_indices'] and all(certain)
                else:assert r['witness'] is None and r['negative_certificate']
            processed+=1
    assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
assert processed==summary['processed'] and dict(counts)==summary['counts'] and 'Ran 12 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');complete=processed==len(expected_queries) and counts['UNKNOWN_CENSORED']==0;dump(out/'independent_option_full_key_audit.json',dict(status='pass_independent_option_full_key_oracle',P1=True,P2=True,P3=True,P4=complete,P5=True,questions=processed,registered=len(expected_queries),counts=dict(counts),by_mode={k:dict(v) for k,v in by_mode.items()},all_questions_complete=complete,positive_full_completion_certificates=positive,full_keys_per_mode=dict(BINARY=120,PUA_EXTRA=1320),no_search_or_reduction_helper_import=True,no_native_or_language_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',questions=processed,counts=dict(counts),complete=complete))
