"""Independent grouped signature and literal full-key audit, no adapter imports."""
from pathlib import Path
import sys,time,gzip,json,math,hashlib,itertools,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E600_preregistration.json','data/metadata/E600_input_freeze.json','data/metadata/E600_output_freeze.json']:verify_bindings(load(p)['bindings'])
verify_bindings(load('data/metadata/E600_input_freeze.json')['audit_only_bindings']);check_guard('E600_OPTION_CAPACITY_TRANSFER');out=Path('results/E600/v1');p=load('data/metadata/E600_preregistration.json');start=time.monotonic()
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
controls=read(out/'controls.jsonl.gz');records=read(out/'transferred_records.jsonl.gz');prior=read(out/'target_prior_AUDIT_ONLY.jsonl.gz');models={m['model_id']:m for m in load('results/E598/v1/models.json')};queries=read('results/E598/v1/queries.jsonl.gz');needed={c[k] for c in controls for k in ['source_query_id','target_query_id']};source_answers={}
for path in load('results/E598/v1/summary.json')['decision_batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            r=json.loads(line)
            if r['query_id'] in needed:source_answers[r['query_id']]=r
assert len(controls)==len(records)==len(prior)==9489
def pattern(spec,qs):
    ids={};raw_pattern=[]
    for group in spec['observed_option_groups']:
        for raw in group:
            row=[]
            for atom in raw:
                if atom not in ids:ids[atom]=len(ids)
                row.append(ids[atom])
            raw_pattern.append(row)
    flat=dict(plaintext_words=spec['plaintext_words'],unit_inventory=spec['unit_inventory'],max_codeword_length=spec['max_codeword_length'],raw_pattern=raw_pattern,both_original_and_auxiliary_capacity_must_be_sufficient=True);payload=dict(flat_positive_pattern_payload=flat,option_group_sizes=[len(g) for g in spec['observed_option_groups']],query_units_and_patterns=[[w,[ids[c] for c in raw]] for w,raw in qs],positive_disjunction_capacity_only=True);return payload,ids
counts=collections.Counter();families={};fitting_cache={};extension_cache={};positive=0
for i,(c,r,audit) in enumerate(zip(controls,records,prior)):
    assert c['case_id']==r['case_id']==audit['case_id']==i;srcq=queries[c['source_query_id']];dstq=queries[c['target_query_id']];sm=models[srcq['model_id']];tm=models[dstq['model_id']];source=sm['spec'];target=tm['spec'];assert sm['mode']=='BINARY' and tm['mode']=='PUA_EXTRA' and sm['profile']==tm['profile'] and sm['group_configuration']==tm['group_configuration']<95;assert c['source_spec']==source and c['target_spec']==target and c['source_queries']==srcq['constraints'] and c['target_queries']==dstq['constraints'];assert c['source_result']==source_answers[c['source_query_id']]['result'] and audit['prior_target_result']==source_answers[c['target_query_id']]['result'];assert r['source_query_id']==c['source_query_id'] and r['target_query_id']==c['target_query_id']
    sp,sids=pattern(source,c['source_queries']);tp,tids=pattern(target,c['target_queries']);assert sp==tp;assert r['signature']==hashlib.sha256(json.dumps(sp,sort_keys=True,separators=(',',':')).encode()).hexdigest();D=sum(len(target['atom_alphabet'])**n for n in [1,2]);assert D==12 and sum(len(source['atom_alphabet'])**n for n in [1,2])==6;alphabet=[a for a in target['atom_alphabet'] if a in tids]
    for atom in target['atom_alphabet']:
        if alphabet and sum(len(alphabet)**n for n in [1,2])>=3:break
        if atom not in tids:alphabet.append(atom)
    expected_aux=dict(target,atom_alphabet=alphabet);red=r['reduction'];assert red['status']=='EQUIVALENT_POSITIVE_OPTION_EXISTENCE' and red['original_domain']==D and red['auxiliary_model']==expected_aux and red['auxiliary_domain']==sum(len(alphabet)**n for n in [1,2])>=3;assert red['removed_atoms']==[a for a in target['atom_alphabet'] if a not in alphabet] and red['flattened_routes_only_for_atom_retention_not_conjunctive_observations'];assert pattern(expected_aux,c['target_queries'])[0]==tp
    words=sorted(set(map(tuple,target['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in target['observed_option_groups']];family_id=tm['profile']
    if family_id not in families:
        values=[''.join(v) for n in [1,2] for v in itertools.product(target['atom_alphabet'],repeat=n)];keys=[dict(zip([0,1,2],v)) for v in itertools.permutations(values,3)];assert len(keys)==1320;families[family_id]=[(key,[''.join(key[u] for u in w) for w in words]) for key in keys]
    family=families[family_id]
    if dstq['model_id'] not in fitting_cache:fitting_cache[dstq['model_id']]=[j for j,(key,encoded) in enumerate(family) if all(set(group)&set(encoded) for group in groups)]
    wi={w:j for j,w in enumerate(words)};allowed={j for j in fitting_cache[dstq['model_id']] if all(family[j][1][wi[tuple(w)]]==raw for w,raw in c['target_queries'])};expected='POSSIBLE' if allowed else 'IMPOSSIBLE';assert r['status']==expected==c['source_result']['status']==audit['prior_target_result']['status'];counts[expected]+=1
    if expected=='POSSIBLE':
        positive+=1;w=r['target_certificate'];key=dict(w['bindings']);source_w=c['source_result']['witness'];source_key=dict(source_w['bindings']);reverse={n:a for a,n in tids.items()};rename={a:reverse[n] for a,n in sids.items()};assert all(set(v)<=set(sids) for v in source_key.values());mapped={u:''.join(rename[a] for a in v) for u,v in source_key.items()};assert key==mapped and len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]);assert all(1<=len(v)<=2 and set(v)<=set(target['atom_alphabet']) for v in key.values());certain=[[[option,j] for option,raw in enumerate(g) for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for g in groups];assert all(certain) and w['certain_option_lexical_witness_indices']==certain and w['unassigned_units']==[u for u in [0,1,2] if u not in key];assert w['transported_queries']==c['target_queries'] and w['source_completion_count']==source_w['full_completion_count']==math.perm(6-len(key),3-len(key))
        signature=(family_id,tuple(sorted(key.items())))
        if signature not in extension_cache:extension_cache[signature]={j for j,(full,encoded) in enumerate(family) if all(full[u]==v for u,v in key.items())}
        extensions=extension_cache[signature];assert extensions and extensions<=allowed and len(extensions)==w['full_completion_count']==math.perm(12-len(key),3-len(key));assert w['atom_bijection']==[[a,rename[a]] for a in sids]
    else:assert r['target_certificate'] is None
    if (i+1)%1000==0:assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_audit_progress.json',dict(processed=i+1,seconds=time.monotonic()-start))
assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert dict(counts)==load(out/'summary.json')['counts'];assert time.monotonic()-start<=p['max_seconds'];dump(out/'independent_option_transport_audit.json',dict(status='pass_complete_option_capacity_transport',P1=True,P2=True,P3=True,P4=True,P5=True,questions=9489,counts=dict(counts),positive_completion_families=positive,target_full_keys=1320,no_adapter_search_or_reduction_module_import=True,source_E598_completed_answers_declared_proof_premises=True,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',questions=9489,counts=dict(counts)))
