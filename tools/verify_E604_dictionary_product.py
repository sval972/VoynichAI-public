from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E604_preregistration.json','data/metadata/E604_input_freeze.json','data/metadata/E604_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E604_DICTIONARY_PRODUCT_QUALIFICATION_MATRIX');p=load('data/metadata/E604_preregistration.json');out=Path('results/E604/v1');start=time.monotonic();models={m['model_id']:m for m in load('results/E598/v1/models.json')}
with gzip.open('results/E598/v1/queries.jsonl.gz','rt',encoding='utf8') as f:queries=[json.loads(line) for line in f]
with gzip.open(out/'compilations.jsonl.gz','rt',encoding='utf8') as f:compilations=[json.loads(line) for line in f]
for r in compilations:
    s=models[r['model_id']]['spec'];raws={raw for g in s['observed_option_groups'] for raw in g};pool=sorted({raw[offset:offset+n] for raw in raws for offset in range(len(raw)) for n in range(1,min(s['max_codeword_length'],len(raw)-offset)+1)},key=lambda v:(len(v),v));assert pool==r['literal_pool'] and r['compilation']['true_domain_size']==sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
summary=load(out/'summary.json');families={};extensions={};fitting=[];current=None;processed=0;positive=0;counts=collections.Counter();by_mode={}
for path in summary['decision_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            row=json.loads(line);q=queries[processed];assert row['query_id']==processed and row['model_id']==q['model_id'];m=models[q['model_id']];s=m['spec'];D=sum(len(s['atom_alphabet'])**n for n in [1,2]);words=sorted(set(map(tuple,s['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in s['observed_option_groups']];family_id=(m['mode'],m['profile'])
            if family_id not in families:
                values=[''.join(v) for n in [1,2] for v in itertools.product(s['atom_alphabet'],repeat=n)];keys=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(keys)==(120 if m['mode']=='BINARY' else 1320);families[family_id]=[(key,[''.join(key[u] for u in w) for w in words]) for key in keys]
            family=families[family_id];wi={w:i for i,w in enumerate(words)}
            if current!=m['model_id']:current=m['model_id'];fitting=[i for i,(key,encoded) in enumerate(family) if all(set(g)&set(encoded) for g in groups)]
            allowed={i for i in fitting if all(family[i][1][wi[tuple(w)]]==raw for w,raw in q['constraints'])};r=row['result'];status=r['status'];counts[status]+=1;by_mode.setdefault(m['mode'],collections.Counter())[status]+=1;assert r['timeout_ms']==500 and r['resource_limit']==1000000 and r['compilation']['true_domain_size']==D
            if status=='UNKNOWN_CENSORED':assert r['witness'] is None and r['reason_unknown']
            else:
                assert status==('POSSIBLE' if allowed else 'IMPOSSIBLE') and r['reason_unknown'] is None
                if status=='POSSIBLE':
                    positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]) and all(1<=len(v)<=2 and set(v)<=set(s['atom_alphabet']) for v in key.values());signature=(family_id,tuple(sorted(key.items())))
                    if signature not in extensions:extensions[signature]={i for i,(full,encoded) in enumerate(family) if all(full[u]==v for u,v in key.items())}
                    actual=extensions[signature];assert actual and actual<=allowed and len(actual)==w['full_completion_count']==math.perm(D-len(key),3-len(key));assert w['unassigned_units']==[u for u in [0,1,2] if u not in key];certain=[[[option,i] for option,raw in enumerate(g) for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for g in groups];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];assert w['incidental_model_bindings_removed'] and w['private_sentinels_are_not_literal_codewords']
                else:assert r['witness'] is None and r['negative_certificate']
            processed+=1
    assert time.monotonic()-start<=p['audit_seconds'];dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
assert processed==summary['processed'] and dict(counts)==summary['counts'] and 'Ran 12 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');runtime=load(out/'runtime_provenance.json');assert runtime['version']=='5.1.0' and runtime['function_pointer_OS_module_resolution'] and runtime['all_installed_files_freshly_verified'];assert runtime['native_path'].startswith('environments/E582_z3_5_1_0/site-packages/') and sha(runtime['native_path'])==runtime['native_sha256'];complete=processed==279885 and counts['UNKNOWN_CENSORED']==0;dump(out/'independent_dictionary_product_audit.json',dict(status='pass_dictionary_product_full_key_oracle',P1=True,P2=True,P3=True,P4=complete,P5=True,questions=processed,registered=279885,counts=dict(counts),by_mode={k:dict(v) for k,v in by_mode.items()},positive_completion_families=positive,all_complete=complete,no_graph_compiler_solver_or_search_import=True,pinned_runtime_provenance_verified=True,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',complete=complete,questions=processed,counts=dict(counts)))
