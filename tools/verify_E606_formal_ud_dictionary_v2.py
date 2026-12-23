"""Independent full-key UD enumeration and literal completion-family audit.

Uses previously qualified SP/product oracles, no new graph/compiler/solver.
"""
from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
for p in ['data/metadata/E606_preregistration.json','data/metadata/E606_input_freeze.json','data/metadata/E606_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E606_FORMAL_UD_DICTIONARY_MATRIX');out=Path('results/E606/v1');p=load('data/metadata/E606_preregistration.json');start=time.monotonic()
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
criterion=read(out/'criterion_matrix.jsonl.gz');small=[''.join(v) for n in [1,2] for v in itertools.product('abc',repeat=n)];large=[''.join(v) for n in [1,2] for v in itertools.product('abcde',repeat=n)];expected=[('TERNARY_ALL',[small[i] for i in range(12) if mask>>i&1]) for mask in range(1,4096)]+[('FIVE_ATOM_THREE_CODES',list(v)) for v in itertools.combinations(large,3)];assert len(criterion)==len(expected)==8155;UD_by_codebook={}
for row,(family,values) in zip(criterion,expected):
    assert row['family']==family and row['codewords']==values;a=remainder_decision(values);b=product_decide(values);d=row['graph_result'];assert a['status']==b['status']=='COMPLETE' and d['uniquely_decodable']==a['uniquely_decodable']==b['uniquely_decodable']==row['SP_UD']==row['product_UD']
    if d['collision']:
        c=d['collision'];assert c['left_codewords']!=c['right_codewords'] and ''.join(c['left_codewords'])==''.join(c['right_codewords'])==c['text'] and set(c['left_codewords']+c['right_codewords'])<=set(values)
    if family=='FIVE_ATOM_THREE_CODES':UD_by_codebook[tuple(sorted(large.index(v) for v in values))]=a['uniquely_decodable']
keys=list(itertools.permutations(range(30),3));key_index={v:i for i,v in enumerate(keys)};assert len(keys)==24360;all_mask=(1<<len(keys))-1;ud_mask=0;unit_value_masks=[[0]*30 for _ in range(3)]
for i,key in enumerate(keys):
    bit=1<<i
    if UD_by_codebook[tuple(sorted(key))]:ud_mask|=bit
    for u,value in enumerate(key):unit_value_masks[u][value]|=bit
old={m['model_id']:m for m in load('results/E598/v1/models.json')};models={m['model_id']:m for m in load(out/'models.json')};assert len(models)==8696
for mid,m in models.items():
    original=old[mid];s=m['spec'];base=dict(original['spec']);alphabet=list(base['atom_alphabet']);i=0
    while len(alphabet)<5:
        c=chr(0xe500+i);i+=1
        if c not in alphabet:alphabet.append(c)
    base['atom_alphabet']=alphabet;assert s==base and m['mode']==original['mode'] and m['profile']==original['profile'] and m['constructed_original_domain']==30
queries=read('results/E598/v1/queries.jsonl.gz');families={};extensions={};current=None;counts=collections.Counter();unrestricted=collections.Counter();by_mode={};processed=0;positive=0;UD_removed=0;ordinary_count_overstates=0
for path in load(out/'summary.json')['decision_batches']:
    for row in read(path):
        q=queries[processed];m=models[q['model_id']];s=m['spec'];assert row['query_id']==q['query_id'] and row['model_id']==q['model_id'];family_id=(m['mode'],m['profile']);alphabet=s['atom_alphabet'];values=[''.join(v) for n in [1,2] for v in itertools.product(alphabet,repeat=n)];raws=set(alphabet[:2])|{a+b for a in alphabet[:2] for b in alphabet[:2]};words=sorted(set(map(tuple,s['plaintext_words'])));groups=[sorted(set(g),key=lambda raw:(len(raw),raw)) for g in s['observed_option_groups']]
        if family_id not in families:
            masks={(word,raw):0 for word in words for raw in raws}
            for ki,key in enumerate(keys):
                bit=1<<ki
                for word in words:
                    raw=''.join(values[key[u]] for u in word)
                    if raw in raws:masks[word,raw]|=bit
            raw_masks={raw:0 for raw in raws}
            for (word,raw),mask in masks.items():raw_masks[raw]|=mask
            families[family_id]=(masks,raw_masks)
        masks,raw_masks=families[family_id]
        if current!=m['model_id']:
            current=m['model_id'];fitting=all_mask
            for group in groups:
                union=0
                for raw in group:union|=raw_masks[raw]
                fitting&=union
        allowed=fitting
        for word,raw in q['constraints']:allowed&=masks[tuple(word),raw]
        ud_allowed=allowed&ud_mask;r=row['result'];status=r['status'];counts[status]+=1;by_mode.setdefault(m['mode'],collections.Counter())[status]+=1;unrestricted['POSSIBLE' if allowed else 'IMPOSSIBLE']+=1;assert r['formal_UD_required'] and r['timeout_ms']==500 and r['resource_limit']==1000000 and r['compilation']['true_domain_size']==30
        if allowed and not ud_allowed:UD_removed+=1
        if status=='UNKNOWN_CENSORED':assert r['witness'] is None and r['reason_unknown']
        else:
            assert status==('POSSIBLE' if ud_allowed else 'IMPOSSIBLE') and r['reason_unknown'] is None
            if status=='POSSIBLE':
                positive+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set([0,1,2]) and all(v in values for v in key.values());assert remainder_decision(list(key.values()))['uniquely_decodable'];sig=(family_id,tuple(sorted(key.items())),tuple(sorted(set(alphabet)-{c for g in groups for raw in g for c in raw})))
                if sig not in extensions:
                    ext=all_mask
                    for u,value in key.items():ext&=unit_value_masks[u][values.index(value)]
                    fresh=sorted(set(alphabet)-{c for g in groups for raw in g for c in raw});unused=[u for u in [0,1,2] if u not in key];fresh_mask=0
                    for assigned in itertools.permutations(fresh,len(unused)):
                        full=dict(key);full.update(zip(unused,assigned));ids=tuple(values.index(full[u]) for u in [0,1,2]);fresh_mask|=1<<key_index[ids]
                    extensions[sig]=(ext,fresh_mask)
                ext,fresh_mask=extensions[sig];assert ext and not ext&~allowed and fresh_mask and not fresh_mask&~ud_allowed;assert ext.bit_count()==w['full_completion_count']==math.perm(30-len(key),3-len(key));fresh=sorted(set(alphabet)-{c for g in groups for raw in g for c in raw});unused=[u for u in [0,1,2] if u not in key];assert w['unassigned_units']==unused and fresh_mask.bit_count()==w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh),len(unused));assert w['full_completion_count_is_unrestricted_positive_not_UD_count'] and w['formal_UD_partial_key'] and w['UD_fresh_singleton_family_not_all_UD_keys'];full=dict(w['one_full_formal_UD_key']);assert len(full)==3 and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh for u in unused) and len(set(full.values()))==3;assert fresh_mask>>key_index[tuple(values.index(full[u]) for u in [0,1,2])]&1;assert remainder_decision(list(full.values()))['uniquely_decodable'];certain=[[[j,i] for j,raw in enumerate(g) for i,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for g in groups];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];ordinary_count_overstates+=ext.bit_count()>(ext&ud_mask).bit_count()
            else:assert r['witness'] is None and r['negative_certificate']
        processed+=1
    assert time.monotonic()-start<=p['audit_seconds'];dump(out/'independent_audit_progress.json',dict(processed=processed,seconds=time.monotonic()-start))
summary=load(out/'summary.json');assert processed==summary['processed'] and dict(counts)==summary['counts'];assert 'Ran 22 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');runtime=load(out/'runtime_provenance.json');assert runtime['version']=='5.1.0' and runtime['function_pointer_OS_module_resolution'] and runtime['all_installed_files_freshly_verified'] and sha(runtime['native_path'])==runtime['native_sha256'];complete=processed==279885 and counts['UNKNOWN_CENSORED']==0;dump(out/'independent_formal_UD_full_key_audit.json',dict(status='pass_formal_UD_full_key_and_explicit_completion_audit',P1=True,P2=True,P3=True,P4=True,P5=complete,questions=processed,registered=279885,counts=dict(counts),unrestricted_counts_same_expanded_inputs=dict(unrestricted),unrestricted_possible_but_UD_impossible_questions=UD_removed,positive_certificates_with_non_UD_unrestricted_completions=ordinary_count_overstates,by_mode={k:dict(v) for k,v in by_mode.items()},criterion_codebooks=8155,full_keys_per_model=24360,full_UD_keys_per_model=ud_mask.bit_count(),positive_completion_families=positive,all_complete=complete,no_new_graph_compiler_or_solver_import=True,no_native_inference=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',complete=complete,questions=processed,counts=dict(counts),UD_removed=UD_removed,non_UD_unrestricted_families=ordinary_count_overstates))
