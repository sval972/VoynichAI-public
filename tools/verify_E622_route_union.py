"""Independent complete-key family sets and native Cartesian pack audit."""
from pathlib import Path
import sys,gzip,json,itertools,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for name in ['preregistration','output_freeze']:verify_bindings(load('data/metadata/E622_'+name+'.json')['bindings'])
check_guard('E622_CARTESIAN_UNION_QUALIFICATION_AND_PACK');p=load('data/metadata/E622_preregistration.json');out=Path('results/E622/v1');qual=out/'QUAL';native=out/'NATIVE'
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(x) for x in f]
source_models={m['model_id']:m for m in load('results/E598/v1/models.json')};families={};codebooks={};by_model={};eqcache={};overlap=collections.Counter();processed=0;projected=0;qsummary=load(qual/'summary.json')
def family(s):
    identity=json.dumps({k:s[k] for k in ['plaintext_words','unit_inventory','atom_alphabet','max_codeword_length']},sort_keys=True)
    if identity in families:return identity,families[identity]
    values=[''.join(v) for n in range(1,s['max_codeword_length']+1) for v in itertools.product(s['atom_alphabet'],repeat=n)];keys=[dict(zip(s['unit_inventory'],v)) for v in itertools.permutations(values,len(s['unit_inventory']))];assert len(keys) in [120,1320];data=[];ud=set()
    for i,key in enumerate(keys):
        outputs={tuple(w):''.join(key[u] for u in w) for w in s['plaintext_words']};data.append((key,outputs));sig=tuple(sorted(key.values()))
        if sig not in codebooks:
            r=product_decide(list(sig));assert r['status']=='COMPLETE';codebooks[sig]=r['uniquely_decodable']
        if codebooks[sig]:ud.add(i)
    families[identity]=(data,ud);return identity,families[identity]
for path in qsummary['model_batches']:
    for r in read(path):
        m=source_models[r['model_id']];s=m['spec'];choices=list(itertools.product(*s['observed_option_groups']));j=r['joined'];assert j['union_model']==s and j['varying_groups']==len(s['observed_option_groups']) and j['member_prefix_routes']==list(map(list,choices)) and j['member_count']==len(choices) and j['member_full_key_counts_not_additive'];identity,(familydata,ud)=family(s);allowed=set();cells=[set() for route in choices]
        for i,(key,outputs) in enumerate(familydata):
            values=set(outputs.values())
            if all(set(g)&values for g in s['observed_option_groups']):allowed.add(i)
            for cell,route in zip(cells,choices):
                if all(raw in values for raw in route):cell.add(i)
        combined=set().union(*cells);assert allowed==combined;actualmask=sum(1<<i for i in allowed);udmask=sum(1<<i for i in allowed&ud);assert int(r['ordinary_full_key_mask'],16)==actualmask and int(r['formal_UD_full_key_mask'],16)==udmask and r['ordinary_count']==len(allowed) and r['formal_UD_count']==len(allowed&ud);total=sum(map(len,cells));totalud=sum(len(cell&ud) for cell in cells);assert r['sum_member_ordinary_counts']==total and r['sum_member_formal_UD_counts']==totalud;overlap['ordinary_overlapping_models']+=total>len(allowed);overlap['formal_UD_overlapping_models']+=totalud>len(allowed&ud)
        proof=r['partial_projection']
        if allowed:
            assert proof;projected+=1;k=dict(proof['bindings']);assert len(k)==len(proof['bindings'])==len(set(k.values()));cylinder={i for i,(full,outputs) in enumerate(familydata) if all(full[u]==v for u,v in k.items())};D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert len(cylinder)==proof['unrestricted_completion_count']==math.perm(D-len(k),len(s['unit_inventory'])-len(k)) and cylinder<=allowed;known={''.join(k[u] for u in w) for w in s['plaintext_words'] if set(w)<=set(k)};guaranteed=[i for i,route in enumerate(choices) if all(raw in known for raw in route)];assert guaranteed and guaranteed==proof['guaranteed_member_indices'] and all(cylinder<=cells[i] for i in guaranteed)
        else:assert proof is None
        by_model[m['model_id']]=(identity,allowed,ud);processed+=1
    assert time.monotonic()-start<p['max_seconds'];dump(out/'audit_progress.json',dict(models=processed,seconds=time.monotonic()-start))
assert processed==8696 and projected==qsummary['positive_partial_projections'] and dict(overlap)==qsummary['overlap'];source_queries=read('results/E598/v1/queries.jsonl.gz');qindex=0
for path in qsummary['query_batches']:
    for r in read(path):
        q=source_queries[qindex];assert r['query_id']==q['query_id']==qindex and r['model_id']==q['model_id'];identity,allowed,ud=by_model[q['model_id']];constraints=tuple((tuple(w),raw) for w,raw in q['constraints']);sig=identity,constraints
        if sig not in eqcache:eqcache[sig]={i for i,(full,outputs) in enumerate(families[identity][0]) if all(outputs[w]==raw for w,raw in constraints)}
        actual=allowed&eqcache[sig];assert r['ordinary_full_keys']==len(actual) and r['formal_UD_full_keys']==len(actual&ud);qindex+=1
    assert time.monotonic()-start<p['max_seconds']
assert qindex==279885
old={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};ledger={m['model_id']:m for m in load('results/E610/v1/model_augmentation_ledger.json')};records=load(native/'models.json');scope={r['model_id']:r for r in load(native/'model_scope_ledger.json')};questions=read(native/'questions.jsonl.gz');assert len(records)==len(scope)==len(questions)==32;members_seen=set();native_count=0;known_count=0;old_to_union={}
for index,(m,q) in enumerate(zip(records,questions)):
    s=m['spec'];assert q['question_id']=='B'+str(index).zfill(3) and q['model_id']==m['model_id'] and q['kind']==m['kind'] and q['positive_queries']==[] and q['old_model_ids']==m['old_model_ids'];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));fresh=len(set(s['atom_alphabet'])-{a for g in s['observed_option_groups'] for raw in g for a in raw});l=scope[m['model_id']];assert l['original_domain']==D and l['fresh_atoms']==fresh and l['formal_UD_F_ge_M_scope_supported']==(fresh>=len(s['unit_inventory'])) and len(s['observed_option_groups'])==18
    if m['kind']=='KNOWN_BLIND_BASE':
        known_count+=1;assert len(m['old_model_ids'])==1 and s==old[m['old_model_ids'][0]] and ledger[m['old_model_ids'][0]]['kind']=='KNOWN'
    else:
        native_count+=1;mids=m['old_model_ids'];assert len(mids)==len(set(mids))==16 and not set(mids)&members_seen;members_seen.update(mids);oldprefix=set();options=[set() for _ in range(6)]
        for mid in mids:
            o=old[mid];c=ledger[mid];assert c['kind']!='KNOWN' and c['identity']['source']==m['source'] and c['identity']['view']==m['view'] and c['source_cell']['source_cell']['direction']==m['direction'];assert all(s[k]==o[k] for k in s if k!='observed_option_groups') and s['observed_option_groups'][6:]==o['observed_option_groups'][6:];route=tuple(g[0] for g in o['observed_option_groups'][:6]);assert all(len(g)==1 for g in o['observed_option_groups'][:6]);oldprefix.add(route)
            for i,raw in enumerate(route):options[i].add(raw)
            old_to_union[mid]=m
        assert oldprefix==set(itertools.product(*s['observed_option_groups'][:6])) and all(options[i]==set(s['observed_option_groups'][i]) for i in range(6)) and math.prod(map(len,options))==16;assert m['union_bridge']['member_count']==16 and m['union_bridge']['original_domain']==D
assert native_count==known_count==16 and len(members_seen)==256
teachers={r['model_id']:r for r in load('results/E610/v1/control_truth_AUDIT_ONLY.json')}
def literal_contains(key,s):
    assert len(key)==len(set(key.values())) and set(key)<=set(s['unit_inventory']) and all(1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in key.values());outputs={''.join(key[u] for u in w) for w in s['plaintext_words'] if set(w)<=set(key)};return all(set(g)&outputs for g in s['observed_option_groups'])
for m in records:
    if m['kind']=='KNOWN_BLIND_BASE':assert literal_contains(dict(teachers[m['old_model_ids'][0]]['actual_key']),m['spec'])
oldquestions={q['question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};answers=load('results/E611/v1/best_answers_AUDIT_DERIVED.json');native_positive=0;positive_unions=set()
for qid,a in answers.items():
    q=oldquestions[qid]
    if q['positive_queries'] or q['model_id'] not in old_to_union or a['ordinary']['status']!='POSSIBLE':continue
    key=dict(a['ordinary']['witness']['bindings']);m=old_to_union[q['model_id']];assert literal_contains(key,old[q['model_id']]) and literal_contains(key,m['spec']);native_positive+=1;positive_unions.add(m['model_id'])
assert native_positive==8 and 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_cartesian_union_audit.json',dict(status='pass_exact_cartesian_union_full_key_families_and_native_pack',P1=True,P2=True,P3=True,P4=True,P5=True,sourcefree_models=8696,sourcefree_questions=279885,fixtures=8,ordinary_and_full_formal_UD_family_sets_agree=True,overlap=dict(overlap),positive_partial_cylinder_projections=projected,native_union_models=16,native_base_members=256,known_blind_models=16,new_blind_questions=32,all_known_teachers_contained=True,all_eight_old_native_base_positive_keys_contained=True,old_positive_keys_cover_union_models=sorted(positive_unions),formal_scope_supported=sum(r['formal_UD_F_ge_M_scope_supported'] for r in scope.values()),no_union_helper_or_native_solver_import=True,no_new_native_cipher_decision=True,seconds=time.monotonic()-start));print(load(out/'independent_cartesian_union_audit.json'))
