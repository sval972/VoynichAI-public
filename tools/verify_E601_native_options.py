"""Independent resource, grouped-formula and member literal-certificate audit."""
from pathlib import Path
import sys,gzip,json,math,hashlib,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E601_preregistration.json','data/metadata/E601_input_freeze.json','data/metadata/E601_output_freeze.json']:verify_bindings(load(p)['bindings'])
verify_bindings(load('data/metadata/E601_input_freeze.json')['audit_only_bindings']);check_guard('E601_EXPANDED_NATIVE_OPTION_DECISIONS');out=Path('results/E601/v1');models={m['model_id']:m for m in load('results/E590/v1/models.json')};lexica=load('results/E590/v1/lexica.json');alphabets=load('results/E590/v1/alphabets.json');native=[r for r in load('results/E590/v1/native_cells.json') if r['max_codeword_length']==2];by_mid={r['model_id']:r for r in native};selected=load('results/E599/v1/selection.json')['selected_words'];routes={(r['source'],r['word']):r for r in load('results/E599/v1/source_option_routes.json')};teachers=load('results/E590/v1/control_truth_AUDIT_ONLY.json');teacher_by_mid={r['model_id']:r for r in teachers};spellings={}
for source,a in alphabets.items():
    rows=[line.split() for line in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip()];assert all(len(row)==2 for row in rows);table=dict(rows);assert len(table)==len(rows) and sorted(table)==a['formal_labels'];assert a['atom_alphabet']==[chr(0xe000+i) for i in range(len(table))] and a['label_to_atom']==dict(zip(a['formal_labels'],a['atom_alphabet']));spellings[source]={a['label_to_atom'][label]:table[label] for label in a['formal_labels']}
for lex in lexica.values():
    symbols=sorted(set(''.join(lex['words'])));assert symbols==lex['unit_symbols'] and lex['unit_inventory']==list(range(len(symbols))) and lex['plaintext_words']==[[symbols.index(c) for c in word] for word in lex['words']]
expected=[];control_expected=[]
def add(kind,mid,groups,qs,cell=None,must=False,evidence=None):
    i=models[mid]['identity'];lex=lexica[i['view']];a=alphabets[i['source']];expected.append(dict(target_id='T'+str(len(expected)).zfill(4),kind=kind,model_id=mid,identity=i,source_cell=cell,original_spec=dict(plaintext_words=lex['plaintext_words'],observed_option_groups=groups,unit_inventory=lex['unit_inventory'],atom_alphabet=a['atom_alphabet'],max_codeword_length=i['max_codeword_length']),positive_queries=qs,must_not_be_impossible=must,source_routes_complete=True,evidence=evidence))
control_data=[]
for t in teachers:
    mid=t['model_id'];identity=models[mid]['identity'];lex=lexica[identity['view']];key=dict(t['actual_key']);units=lex['unit_inventory'];alphabet=alphabets[identity['source']]['atom_alphabet'];indices={c:i for i,c in enumerate(lex['unit_symbols'])};assert set(key)==set(units) and len(key)==len(set(key.values())) and all(1<=len(v)<=identity['max_codeword_length'] and set(v)<=set(alphabet) for v in key.values())
    def encode(word):return ''.join(key[indices[c]] for c in word)
    extra=[w for w in sorted(lex['words']) if w not in t['selected_words'] and len(encode(w))<=128][:6];words=t['selected_words']+extra;raws=[encode(w) for w in words];assert len(words)==12 and raws[:6]==identity['observed_occurrences'];groups=[[raw] for raw in raws[:6]]+[[raw,next(atom for atom in alphabet if atom!=raw[0])+raw[1:]] for raw in raws[6:]];qs=[[[indices[c] for c in word],raw] for word,raw in zip(words,raws)];control_data.append((mid,groups,qs));control_expected.append(dict(model_id=mid,actual_key=t['actual_key'],words=words,true_raws=raws,groups=groups,queries=qs,source_teacher='E590'))
assert control_expected==load(out/'control_truth_AUDIT_ONLY.json')
for mid,groups,qs in control_data:add('KNOWN_SUPPLIED_WORDS',mid,groups,qs,must=True,evidence=dict(teacher_model=mid))
native_groups={};old_types=['okaiin','otol','otaiin','okol','okaly','otaldy']
for cell in native:
    mid=cell['model_id'];i=models[mid]['identity'];a=alphabets[i['source']];renderer=spellings[i['source']];reverse=cell['source_cell']['direction']=='REVERSED_UNITS';groups=[[raw] for raw in i['observed_occurrences']]
    assert [''.join(renderer[c] for c in (raw[::-1] if reverse else raw)) for raw in i['observed_occurrences']]==old_types
    for word in selected:
        r=routes[i['source'],word];assert r['result']['paths_complete'] and r['negative_allowed_only_if_paths_complete'];option=[]
        for codes in r['result']['code_sequences']:
            raw=''.join(a['label_to_atom'][code] for code in (codes[::-1] if reverse else codes));assert ''.join(renderer[c] for c in (raw[::-1] if reverse else raw))==word;option.append(raw)
        assert option and len(option)==len(set(option));groups.append(option)
    native_groups[mid]=groups
for q in load('results/E595/v1/questions.json')[8:14]:add('NATIVE_PRIOR_WORD_CHOICES',q['model_id'],native_groups[q['model_id']],q['constraints'],by_mid[q['model_id']],evidence=dict(experiment='E595',question_id=q['question_id']))
old_cases={r['model_id']:r for r in load('results/E597/v1/cases.json') if r['kind']=='NATIVE_BASE_CHOSEN'}
for mid in ['M0315','M0355','M0443','M0483']:add('NATIVE_RENDERED_UD_WORD_CHOICES',mid,native_groups[mid],old_cases[mid]['selected_equations'],by_mid[mid],evidence=dict(experiment='E597',case_id=old_cases[mid]['case_id'],posthoc_selection_not_language_prior=True))
for mid,groups,qs in control_data:add('KNOWN_BLIND_BASE',mid,groups,[],must=True,evidence=dict(teacher_model=mid))
for cell in native:add('NATIVE_BASE',cell['model_id'],native_groups[cell['model_id']],[],cell,evidence=dict(original_E590_cell_id=cell['cell_id']))
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(line) for line in f]
assert len(cases)==len(expected)==298;classes={};by_tid={};payloads={}
def signature(spec,qs):
    ids={};raw_pattern=[]
    for group in spec['observed_option_groups']:
        for raw in group:
            encoded=[]
            for atom in raw:
                if atom not in ids:ids[atom]=len(ids)
                encoded.append(ids[atom])
            raw_pattern.append(encoded)
    flat=dict(plaintext_words=spec['plaintext_words'],unit_inventory=spec['unit_inventory'],max_codeword_length=spec['max_codeword_length'],raw_pattern=raw_pattern,both_original_and_auxiliary_capacity_must_be_sufficient=True);payload=dict(flat_positive_pattern_payload=flat,option_group_sizes=[len(g) for g in spec['observed_option_groups']],query_units_and_patterns=[[w,[ids[c] for c in raw]] for w,raw in qs],positive_disjunction_capacity_only=True);digest=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest();return digest,payload,ids
def domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
for c,e in zip(cases,expected):
    for field,value in e.items():assert c[field]==value,(c['target_id'],field)
    s=c['original_spec'];D=domain(s);sig,payload,ids=signature(s,c['positive_queries']);assert c['canonical_signature']==sig and c['observed_atom_ids']==ids and c['original_domain']==D>=len(s['unit_inventory']);alphabet=[a for a in s['atom_alphabet'] if a in ids]
    for a in s['atom_alphabet']:
        if alphabet and sum(len(alphabet)**n for n in range(1,s['max_codeword_length']+1))>=len(s['unit_inventory']):break
        if a not in ids:alphabet.append(a)
    assert c['auxiliary_alphabet']==alphabet and c['auxiliary_domain']==domain(dict(s,atom_alphabet=alphabet))>=len(s['unit_inventory']);by_tid[c['target_id']]=c;payloads[c['target_id']]=payload;classes.setdefault(sig,dict(representative_target_id=c['target_id'],members=[]))['members'].append(c['target_id'])
assert classes==load(out/'computation_classes.json')['classes']
def literal(w,s,qs):
    key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(s['unit_inventory']);assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
    for i,word in enumerate(words):
        if set(word)<=set(key):encoded.setdefault(''.join(key[u] for u in word),[]).append(i)
    certain=[[[option,i] for option,raw in enumerate(sorted(set(g),key=lambda raw:(len(raw),raw))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];assert w['unassigned_units']==[u for u in s['unit_inventory'] if u not in key];assert w['full_completion_count']==math.perm(domain(s)-len(key),len(s['unit_inventory'])-len(key))>0
    for word,raw in qs:assert tuple(word) in words and raw in {r for g in s['observed_option_groups'] for r in g} and set(word)<=set(key) and ''.join(key[u] for u in word)==raw
    return key
summary=load(out/'summary.json');decisions={};counts=collections.Counter();positive=0
for n,path in enumerate(summary['decision_paths']):
    r=load(path);sig=list(classes)[n];group=classes[sig];c=by_tid[group['representative_target_id']];s=c['original_spec'];aux=dict(s,atom_alphabet=c['auxiliary_alphabet']);result=r['auxiliary_result'];status=result['status'];assert r['class_index']==n and r['canonical_signature']==sig and r['representative_target_id']==c['target_id'] and r['kind']==c['kind'] and r['model_id']==c['model_id'];assert r['old_keys_teacher_keys_and_prior_statuses_not_parsed_for_search'] and r['original_domain']==domain(s) and r['auxiliary_domain']==domain(aux)==result['codeword_domain_size'];assert 0<result['time_limit_seconds']<=15 and result['seconds']>=0;counts[status]+=1;decisions[sig]=r
    if any(by_tid[t]['must_not_be_impossible'] for t in group['members']):assert status!='IMPOSSIBLE'
    if status=='POSSIBLE':
        positive+=1;key=literal(result['witness'],aux,c['positive_queries']);assert all(set(v)<=set(c['observed_atom_ids']) for v in key.values());assert literal(r['original_certificate'],s,c['positive_queries'])==key;assert r['original_certificate']['transported_queries']==c['positive_queries'] and r['original_certificate']['source_completion_count']==result['witness']['full_completion_count']
    elif status=='IMPOSSIBLE':assert result['witness'] is None and r['original_certificate'] is None and result['negative_certificate'] and result['stop_reason'] is None and c['source_routes_complete']
    else:assert status=='UNKNOWN_CENSORED' and result['witness'] is None and r['original_certificate'] is None and result['stop_reason'] in ['TIME_CAP','NODE_CAP','STATE_CAP']
assert dict(counts)==summary['counts'] and summary['processed_classes']==len(decisions) and summary['halt'] is None
projections=[];by_kind={}
for c in cases:
    rec=decisions.get(c['canonical_signature']);row=dict(target_id=c['target_id'],kind=c['kind'],model_id=c['model_id'],source_cell=c['source_cell'],canonical_signature=c['canonical_signature'],original_domain=c['original_domain'],status=rec['auxiliary_result']['status'] if rec else 'NOT_RUN_E601',representative_target_id=rec['representative_target_id'] if rec else None,positive_certificate=None,no_fresh_target_solver_run=True,qualified_custom_negative_not_paired_native_solver_confirmation=True)
    if rec and rec['auxiliary_result']['status']=='POSSIBLE':
        rep=by_tid[rec['representative_target_id']];assert payloads[rep['target_id']]==payloads[c['target_id']];reverse={i:atom for atom,i in c['observed_atom_ids'].items()};rename={atom:reverse[i] for atom,i in rep['observed_atom_ids'].items()};source_key=dict(rec['original_certificate']['bindings']);key={u:''.join(rename[a] for a in v) for u,v in source_key.items()};s=c['original_spec'];words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
        for i,word in enumerate(words):
            if set(word)<=set(key):encoded.setdefault(''.join(key[u] for u in word),[]).append(i)
        cert=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in s['unit_inventory'] if u not in key],full_completion_count=math.perm(domain(s)-len(key),len(s['unit_inventory'])-len(key)),certain_option_lexical_witness_indices=[[[option,i] for option,raw in enumerate(sorted(set(g),key=lambda raw:(len(raw),raw))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']]);literal(cert,s,c['positive_queries']);row['positive_certificate']=cert
    if row['status']=='IMPOSSIBLE':assert not c['must_not_be_impossible'] and c['source_routes_complete']
    projections.append(row);by_kind.setdefault(c['kind'],collections.Counter())[row['status']]+=1
savegz(out/'all_target_projections_AUDIT_DERIVED.jsonl.gz',projections);assert 'Ran 7 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_expanded_native_audit.json',dict(status='pass_independent_expanded_native_literal_audit',P1=True,P2=True,P3=True,P4=True,P5=True,registered_targets=298,registered_classes=len(classes),processed_classes=len(decisions),class_counts=dict(counts),positive_representative_certificates=positive,target_counts_by_kind={kind:dict(counts) for kind,counts in by_kind.items()},all_registered_classes_processed=len(decisions)==len(classes),all_native_route_lists_complete=True,no_route_adapter_search_or_capacity_module_import=True,no_language_ranking_or_translation_claim=True));print(dict(status='AUDITED',classes=len(decisions),class_counts=dict(counts),targets={kind:dict(counts) for kind,counts in by_kind.items()}))
