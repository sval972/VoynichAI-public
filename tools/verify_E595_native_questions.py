"""Independent literal/prior audit; neither search nor reduction helper imported."""
from pathlib import Path
import sys,json,hashlib,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E595_preregistration.json','data/metadata/E595_input_freeze.json','data/metadata/E595_output_freeze.json']:verify_bindings(load(p)['bindings'])
verify_bindings(load('data/metadata/E595_input_freeze.json')['audit_only_bindings'])
check_guard('E595_NATIVE_CUSTOM_DECISIONS')
out=Path('results/E595/v1');models=load('results/E590/v1/models.json');by_id={m['model_id']:m for m in models};lexica=load('results/E590/v1/lexica.json');alphabets=load('results/E590/v1/alphabets.json');plans={r['model_id']:r for r in load('results/E592/v1/native_auxiliary_plan.json')};supplied_classes=load('results/E592/v1/native_equivalence_classes.json')['classes'];teachers={r['model_id']:r for r in load('results/E590/v1/control_truth_AUDIT_ONLY.json')};classes={};specs={};signatures={};atom_ids={}
def capacity(s):return sum(len(s['atom_alphabet'])**i for i in range(1,s['max_codeword_length']+1))
for m in models:
    mid=m['model_id'];i=m['identity'];lex=lexica[i['view']];s=dict(plaintext_words=lex['plaintext_words'],unit_inventory=lex['unit_inventory'],observed_occurrences=i['observed_occurrences'],atom_alphabet=alphabets[i['source']]['atom_alphabet'],max_codeword_length=i['max_codeword_length']);specs[mid]=s;ids={};pattern=[]
    for raw in s['observed_occurrences']:
        row=[]
        for c in raw:
            if c not in ids:ids[c]=len(ids)
            row.append(ids[c])
        pattern.append(row)
    payload=dict(plaintext_words=s['plaintext_words'],unit_inventory=s['unit_inventory'],max_codeword_length=s['max_codeword_length'],raw_pattern=pattern,both_original_and_auxiliary_capacity_must_be_sufficient=True);sig=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest();signatures[mid]=sig;atom_ids[mid]=ids;classes.setdefault(sig,[]).append(mid);plan=plans[mid];assert sig==plan['canonical_signature'] and ids==plan['observed_atom_ids'];assert capacity(s)==plan['original_domain']>=len(s['unit_inventory']);a=list(c for c in s['atom_alphabet'] if c in ids)
    for c in s['atom_alphabet']:
        if a and sum(len(a)**j for j in range(1,s['max_codeword_length']+1))>=len(s['unit_inventory']):break
        if c not in ids:a.append(c)
    assert a==plan['auxiliary_alphabet'] and capacity(dict(s,atom_alphabet=a))==plan['auxiliary_domain']>=len(s['unit_inventory'])
assert classes==supplied_classes and len(classes)==200
known=sorted(group[0] for group in classes.values() if by_id[group[0]]['population']=='KNOWN_CONTROL');native=sorted(group[0] for group in classes.values() if by_id[group[0]]['population']=='NATIVE_TRAIN' and specs[group[0]]['max_codeword_length']==2);assert len(known)==8 and len(native)==96
prior={r['model_id']:r for r in (load(p) for p in load('results/E590/v1/summary.json')['decision_paths'])};prior_positive_classes={signatures[mid] for mid,r in prior.items() if r['result']['status']=='POSSIBLE'};expected=[]
def add(kind,mid,constraints,must=False,origin=None):expected.append(dict(question_id=len(expected),kind=kind,model_id=mid,constraints=constraints,canonical_signature=signatures[mid],must_not_be_impossible=must,origin=origin))
for mid in known:
    lex=lexica[by_id[mid]['identity']['view']];t=teachers[mid];ws=[[lex['unit_symbols'].index(c) for c in word] for word in t['selected_words']];add('KNOWN_SUPPLIED_WORDS',mid,[[w,r] for w,r in zip(ws,specs[mid]['observed_occurrences'])],True,dict(teacher_model=mid,mode=t['mode']))
for path in load('results/E590/v1/summary.json')['decision_paths']:
    r=load(path);mid=r['model_id']
    if r['result']['status']!='POSSIBLE' or by_id[mid]['population']!='NATIVE_TRAIN':continue
    s=specs[mid];words=sorted(set(map(tuple,s['plaintext_words'])));key=dict(r['result']['witness']['bindings']);constraints=[]
    for raw in sorted(set(s['observed_occurrences'])):
        choices=[w for w in words if set(w)<=set(key) and ''.join(key[u] for u in w)==raw];assert choices;constraints.append([list(choices[0]),raw])
    add('NATIVE_CANDIDATE_WORDS',mid,constraints,True,dict(experiment='E590',decision_path=path))
for mid in known:add('KNOWN_BLIND_BASE',mid,[],True)
for mid in native:add('NATIVE_BASE',mid,[],signatures[mid] in prior_positive_classes)
assert len(expected)==118 and expected==load(out/'questions.json')
def literal(w,s,queries):
    key=dict(w['bindings']);units=s['unit_inventory'];D=capacity(s);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(units);assert all(isinstance(v,str) and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for v in key.values());words=sorted(set(map(tuple,s['plaintext_words'])));certain=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in sorted(set(s['observed_occurrences']))];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert w['unassigned_units']==[u for u in units if u not in key];assert w['full_completion_count']==math.perm(D-len(key),len(units)-len(key)) and w['full_completion_count']>0
    for word,raw in queries:assert tuple(word) in words and raw in s['observed_occurrences'] and set(word)<=set(key) and ''.join(key[u] for u in word)==raw
    return key
summary=load(out/'summary.json');counts=collections.Counter();by_kind={};base={};positives=0;paired=0
for n,path in enumerate(summary['decision_paths']):
    rec=load(path);q=expected[n];mid=q['model_id'];s=specs[mid];aux=dict(s,atom_alphabet=plans[mid]['auxiliary_alphabet']);r=rec['auxiliary_result'];status=r['status'];assert rec['question_id']==n and rec['kind']==q['kind'] and rec['model_id']==mid and rec['source_keys_and_prior_answers_not_parsed_for_search'];assert rec['original_domain']==capacity(s) and rec['auxiliary_domain']==capacity(aux)==r['codeword_domain_size'];assert 0<r['time_limit_seconds']<=15 and r['seconds']>=0;counts[status]+=1;by_kind.setdefault(q['kind'],collections.Counter())[status]+=1
    if q['must_not_be_impossible']:assert status!='IMPOSSIBLE'
    if status=='POSSIBLE':
        positives+=1;key=literal(r['witness'],aux,q['constraints']);assert all(set(v)<=set(atom_ids[mid]) for v in key.values());original=rec['original_certificate'];assert literal(original,s,q['constraints'])==key;assert original['transported_queries']==q['constraints'] and original['source_completion_count']==r['witness']['full_completion_count']
    elif status=='IMPOSSIBLE':assert r['witness'] is None and rec['original_certificate'] is None and r['negative_certificate'] and r['stop_reason'] is None
    else:assert status=='UNKNOWN_CENSORED' and r['witness'] is None and rec['original_certificate'] is None and r['stop_reason'] in ['TIME_CAP','NODE_CAP','STATE_CAP']
    if q['kind'] in ['NATIVE_BASE','KNOWN_BLIND_BASE']:
        base[signatures[mid]]=rec
        for member in classes[signatures[mid]]:
            if member not in prior or prior[member]['result']['status'] not in ['POSSIBLE','IMPOSSIBLE']:continue
            if status in ['POSSIBLE','IMPOSSIBLE']:assert status==prior[member]['result']['status'];paired+=1
assert dict(counts)==summary['counts'] and len(summary['decision_paths'])==summary['processed'] and summary['halt'] is None
def project(mid):
    sig=signatures[mid];s=specs[mid];old=prior.get(mid);rec=base.get(sig);row=dict(model_id=mid,original_E590_status=old['result']['status'] if old else 'NOT_RUN',canonical_signature=sig,original_domain=capacity(s),no_fresh_target_solver_run=True)
    if s['max_codeword_length']==1 and by_id[mid]['population']=='NATIVE_TRAIN':row.update(status='NOT_REEVALUATED_E595',separate_E505_inversion_exclusion=True);return row
    if rec is None:row.update(status='NOT_RUN_E595');return row
    r=rec['auxiliary_result'];row.update(status=r['status'],representative_model=rec['model_id'],proof_origin='E592_EXACT_POSITIVE_EXISTENCE_AND_CANONICAL_SIGNATURE',original_certificate=None)
    if r['status']=='POSSIBLE':
        rep=rec['model_id'];w=rec['original_certificate'];target_atoms={i:c for c,i in atom_ids[mid].items()};rename={c:target_atoms[i] for c,i in atom_ids[rep].items()};key={u:''.join(rename[c] for c in v) for u,v in w['bindings']};words=sorted(set(map(tuple,s['plaintext_words'])));cert=dict(bindings=[[u,key[u]] for u in sorted(key)],unassigned_units=[u for u in s['unit_inventory'] if u not in key],full_completion_count=math.perm(capacity(s)-len(key),len(s['unit_inventory'])-len(key)),certain_lexical_witness_indices=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in sorted(set(s['observed_occurrences']))]);literal(cert,s,[]);row['original_certificate']=cert
    return row
native_cells=[dict(cell=cell,**project(cell['model_id'])) for cell in load('results/E590/v1/native_cells.json')];known_projection=[project(m['model_id']) for m in models if m['population']=='KNOWN_CONTROL'];assert len(native_cells)==512 and len(known_projection)==16
dump(out/'native_cell_projection_AUDIT_DERIVED.json',native_cells);dump(out/'known_control_projection_AUDIT_DERIVED.json',known_projection)
dump(out/'independent_native_literal_audit.json',dict(status='pass_independent_native_literal_and_prior_audit',P1=True,P2=True,P3=True,P4=True,P5=True,questions=summary['processed'],registered=118,counts=dict(counts),by_kind={k:dict(v) for k,v in by_kind.items()},positive_certificates=positives,completed_prior_member_comparisons=paired,native_L2_projected_counts=dict(collections.Counter(r['status'] for r in native_cells if r['cell']['max_codeword_length']==2)),no_search_or_reduction_helper_import=True,no_semantic_or_language_claim=True));print(dict(status='AUDITED',counts=dict(counts),by_kind={k:dict(v) for k,v in by_kind.items()},paired=paired))
