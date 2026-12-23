"""Independent source-evidence coverage, literal keys and family consistency.

No extension adapter, producer, dictionary compiler or solver import.
"""
from pathlib import Path
import sys,gzip,json,math,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for p in ['data/metadata/E614_preregistration.json','data/metadata/E614_input_freeze.json','data/metadata/E614_output_freeze.json']:verify_bindings(load(p)['bindings'])
verify_bindings(load('data/metadata/E614_input_freeze.json')['source_file_bindings']);check_guard('E614_CONSTRUCTIVE_NATIVE_FORMAL_FAMILY');out=Path('results/E614/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
def equations(qs):return tuple(sorted({(tuple(word),raw) for word,raw in qs}))
models={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};questions=read('results/E605/v1/questions.jsonl.gz');lookup={(q['model_id'],equations(q['positive_queries'])):q['question_id'] for q in questions};expected={};hashes={}
def digest(path):
    if path not in hashes:hashes[path]=sha(path)
    return hashes[path]
def evidence_key(ref):return (ref['experiment'],ref['source_path'],ref['source_id'],ref['status'])
for eid,folder in [('E605','results/E605/v1'),('E608_BASE','results/E608/v1/BASE')]:
    for path in load(folder+'/summary.json')['decision_paths']:
        row=load(path);r=row['result'];status=r['status']
        if status not in ['POSSIBLE','IMPOSSIBLE']:continue
        ref=dict(experiment=eid,format='DIRECT_DECISION_JSON',source_path=path,source_sha256=digest(path),source_id=row['question_id'],status=status);assert questions[int(row['question_id'][1:])]['model_id']==row['model_id'];key=evidence_key(ref);assert key not in expected;expected[key]=dict(ref=ref,question_id=row['question_id'],bindings=tuple(sorted(map(tuple,r['witness']['bindings']))) if status=='POSSIBLE' else None)
        if status=='IMPOSSIBLE':assert r['negative_certificate'] and r['witness'] is None and r['reason_unknown'] is None
for eid in ['E601','E602']:
    case_path='results/'+eid+'/v1/cases.jsonl.gz';case_map={r['target_id']:r for r in read(case_path)};path='results/'+eid+'/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz'
    for r in read(path):
        status=r['status'] if eid=='E601' else r['fresh_status']
        if status!='POSSIBLE':continue
        c=case_map[r['target_id']];assert c['original_spec']==models[c['model_id']];qid=lookup[c['model_id'],equations(c['positive_queries'])];ref=dict(experiment=eid,format='ORIGIN_PROJECTION_GZIP',source_path=path,source_sha256=digest(path),source_id=r['target_id'],status='POSSIBLE',case_input_path=case_path,case_input_sha256=digest(case_path));key=evidence_key(ref);assert key not in expected;expected[key]=dict(ref=ref,question_id=qid,bindings=tuple(sorted(map(tuple,r['positive_certificate']['bindings']))))
cases=read(out/'cases.jsonl.gz');actual=set();ordinary_counts=collections.Counter();variants=0
for q,c in zip(questions,cases):
    for field in ['question_id','model_id','positive_queries','origin_refs']:assert c[field]==q[field]
    seenkeys=set()
    for ref in c['negative_refs']:
        key=evidence_key(ref);e=expected[key];assert key not in actual and e['ref']==ref and e['question_id']==q['question_id'] and e['bindings'] is None;actual.add(key)
    for v in c['positive_variants']:
        key=tuple(sorted(map(tuple,v['bindings'])));assert key not in seenkeys and len(key)==len(dict(key)) and v['source_refs'];seenkeys.add(key);variants+=1
        for ref in v['source_refs']:
            k=evidence_key(ref);e=expected[k];assert k not in actual and e['ref']==ref and e['question_id']==q['question_id'] and e['bindings']==key;actual.add(k)
    assert not (c['negative_refs'] and c['positive_variants']);status='IMPOSSIBLE' if c['negative_refs'] else 'POSSIBLE' if c['positive_variants'] else 'UNKNOWN_CENSORED';assert status==c['ordinary_evidence_status'];ordinary_counts[status]+=1
assert len(cases)==512 and actual==set(expected);prep=load(out/'preparation_summary.json');assert prep['distinct_positive_key_variants']==variants and prep['ordinary_status_counts']==dict(ordinary_counts);fresh={load(path)['question_id']:load(path)['result']['status'] for path in load('results/E608/v1/UD/summary.json')['decision_paths']};bestordinary=load('results/E608/v1/ordinary_delayed_reference_comparison_AUDIT_DERIVED.json')['best_status_by_question'];assert all(c['ordinary_evidence_status']==bestordinary[c['question_id']] for c in cases)
def is_UD(values):
    if not values:return True
    a=remainder_decision(values);b=product_decide(values);assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];return a['uniquely_decodable']
def literal(w,s,qs):
    key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(s['unit_inventory']) and all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());words=sorted(set(map(tuple,s['plaintext_words'])));enc={}
    for i,word in enumerate(words):
        if set(word)<=set(key):enc.setdefault(''.join(key[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in enc.get(raw,[])] for g in s['observed_option_groups']];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];needed={u for g in certain for option,i in g for u in words[i]}
    for word,raw in qs:assert set(word)<=set(key) and ''.join(key[u] for u in word)==raw;needed.update(word)
    assert needed==set(key);unused=[u for u in s['unit_inventory'] if u not in key];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));fresh_atoms=sorted(set(s['atom_alphabet'])-{ch for g in s['observed_option_groups'] for raw in g for ch in raw});assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(D-len(key),len(unused)) and w['full_completion_count_is_unrestricted_positive_not_UD_count'] and w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh_atoms),len(unused));full=dict(w['one_full_formal_UD_key']);assert len(full)==len(w['one_full_formal_UD_key'])==len(set(full.values()))==len(s['unit_inventory']) and set(full)==set(s['unit_inventory']) and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh_atoms for u in unused);assert is_UD(list(key.values())) and is_UD(list(full.values()));return key
summary=load(out/'summary.json');counts=collections.Counter();attempt_counts=collections.Counter();best=collections.Counter();new_positive=0;new_negative=0;projections=[];byq={};proven_positive=0
for index,path in enumerate(summary['decision_paths']):
    c=cases[index];q=questions[index];s=models[c['model_id']];row=load(path);assert row['question_id']==q['question_id'] and row['model_id']==q['model_id'] and row['no_fresh_solver_call'] and row['no_fresh_UD_answer_parsed'];expected_attempts=1 if c['negative_refs'] or not c['positive_variants'] else len(c['positive_variants']);assert len(row['attempts'])==expected_attempts;statuses=set();positive_witness=None
    for number,attempt in enumerate(row['attempts']):
        r=attempt['result'];status=r['status'];statuses.add(status);attempt_counts[status]+=1;assert attempt['attempt_index']==number and r['premise_family']=='ORDINARY' and r['target_family']=='FORMAL_UD' and r['no_fresh_solver_call']
        if c['negative_refs']:assert attempt['source_refs']==c['negative_refs'] and attempt['ordinary_status']=='IMPOSSIBLE' and attempt['ordinary_bindings'] is None and status=='IMPOSSIBLE' and r['witness'] is None and r['negative_certificate']==dict(rule='ADDED_POSITIVE_CONSTRAINTS',ordinary_negative_implies_formal_UD_negative=True)
        elif c['positive_variants']:
            variant=c['positive_variants'][number];assert attempt['source_refs']==variant['source_refs'] and attempt['ordinary_status']=='POSSIBLE' and attempt['ordinary_bindings']==variant['bindings'] and status in ['POSSIBLE','NEEDS_SEARCH'] and r['negative_certificate'] is None;oldkey=dict(variant['bindings']);assert len(set(oldkey.values()))==len(oldkey);old_UD=is_UD(list(oldkey.values()));F=len(set(s['atom_alphabet'])-{ch for g in s['observed_option_groups'] for raw in g for ch in raw})
            if old_UD and F>=len(s['unit_inventory'])-len(oldkey):assert status=='POSSIBLE'
            if status=='POSSIBLE':key=literal(r['witness'],s,q['positive_queries']);assert all(oldkey[u]==v for u,v in key.items());positive_witness=positive_witness or r['witness'];proven_positive+=1
            else:assert r['witness'] is None and r['reason']
        else:assert not attempt['source_refs'] and attempt['ordinary_status']=='UNKNOWN_CENSORED' and status=='NEEDS_SEARCH' and r['witness'] is None and r['negative_certificate'] is None
    expected_status='POSSIBLE' if 'POSSIBLE' in statuses else 'IMPOSSIBLE' if 'IMPOSSIBLE' in statuses else 'NEEDS_SEARCH';assert row['derived_status']==expected_status and not {'POSSIBLE','IMPOSSIBLE'}<=statuses;counts[expected_status]+=1;fresh_status=fresh.get(q['question_id'],'NOT_RUN_E608_UD');assert not (fresh_status=='IMPOSSIBLE' and expected_status=='POSSIBLE') and not (fresh_status=='POSSIBLE' and expected_status=='IMPOSSIBLE');combined=expected_status if expected_status in ['POSSIBLE','IMPOSSIBLE'] else fresh_status;best[combined]+=1;new_positive+=expected_status=='POSSIBLE' and fresh_status not in ['POSSIBLE','IMPOSSIBLE'];new_negative+=expected_status=='IMPOSSIBLE' and fresh_status not in ['POSSIBLE','IMPOSSIBLE'];byq[q['question_id']]=dict(fresh_status=fresh_status,derived_status=expected_status,best_known_status=combined,positive_certificate=positive_witness)
    for ref in q['origin_refs']:projections.append(dict(**ref,question_id=q['question_id'],model_id=q['model_id'],fresh_UD_status=fresh_status,derived_UD_status=expected_status,best_known_UD_status=combined,no_new_solver_call=True))
assert len(summary['decision_paths'])==summary['processed'] and dict(counts)==summary['derived_question_counts'] and dict(attempt_counts)==summary['attempt_counts'];assert len(projections)==538 and len(byq)==512;savegz(out/'origin_formal_family_projections_AUDIT_DERIVED.jsonl.gz',projections);dump(out/'best_formal_question_evidence_AUDIT_DERIVED.json',byq);kind_counts={}
for r in projections:kind_counts.setdefault(r['experiment']+':'+r['kind'],collections.Counter())[r['best_known_UD_status']]+=1
assert 'Ran 12 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');assert time.monotonic()-start<=300;dump(out/'independent_formal_family_consistency_audit.json',dict(status='pass_all_ordinary_evidence_and_constructive_formal_family_consistency',P1=True,P2=True,P3=True,P4=True,P5=True,questions=512,source_evidence_refs=len(expected),positive_key_variants=variants,derived_question_counts=dict(counts),attempt_counts=dict(attempt_counts),best_known_UD_counts=dict(best),new_constructive_positive_questions_vs_fresh_UD=new_positive,new_negative_family_implications_vs_fresh_UD=new_negative,best_origin_counts_by_kind={k:dict(v) for k,v in kind_counts.items()},positive_formal_completion_certificates=proven_positive,no_contradictions=True,no_adapter_producer_compiler_or_solver_import=True,no_native_UD_negative_from_failed_keys=True,all_questions_processed=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_FORMAL_FAMILY',derived=dict(counts),best=dict(best),new_positive=new_positive,new_negative=new_negative))
