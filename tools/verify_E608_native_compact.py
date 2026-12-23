"""Independent original-input, ordinary-pair and literal formal-UD audit.

Imports qualified SP/product oracles, no dictionary compiler or solver.
"""
from pathlib import Path
import sys,runpy,gzip,json,math,collections,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
start=time.monotonic()
for p in ['data/metadata/E608_preregistration.json','data/metadata/E608_input_freeze.json','data/metadata/E608_output_freeze.json','data/metadata/E608_delayed_reference_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E608_COMPACT_NATIVE_DUAL');out=Path('results/E608/v1')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
for r in load(out/'source_derivation_receipts.json'):
    assert sha(r['source'])==r['source_sha256'];text=Path(r['source']).read_text(encoding='utf8')
    for a,b in r['literal_replacements']:assert a in text;text=text.replace(a,b)
    assert text==Path(r['generated']).read_text(encoding='utf8') and sha(r['generated'])==r['generated_sha256']
runpy.run_path('results/E608/v1/generated/verify_BASE.py',run_name='__main__');base_audit=load(out/'BASE/independent_native_dictionary_audit.json');assert all(base_audit[k] for k in ['P1','P2','P3','P4','P5']);models={m['model_id']:m['spec'] for m in load(out/'BASE/models.json')};questions=read(out/'BASE/questions.jsonl.gz');assert load(out/'UD/models.json')==load(out/'BASE/models.json')==load('results/E605/v1/models.json') and read(out/'UD/questions.jsonl.gz')==questions==read('results/E605/v1/questions.jsonl.gz');old={load(path)['question_id']:load(path)['result']['status'] for path in load('results/E605/v1/summary.json')['decision_paths']};ordinary={load(path)['question_id']:load(path)['result']['status'] for path in load(out/'BASE/summary.json')['decision_paths']};prior_by_question=collections.defaultdict(set)
for r in read(out/'BASE/origin_projections_AUDIT_DERIVED.jsonl.gz'):
    if r['prior_status'] in ['POSSIBLE','IMPOSSIBLE']:prior_by_question[r['question_id']].add(r['prior_status'])
comparisons=0;new_vs_E605=collections.Counter();best={}
for q in questions:
    qid=q['question_id'];a=old.get(qid,'NOT_RUN_E605');b=ordinary.get(qid,'NOT_RUN_E608_BASE');complete=prior_by_question[qid]|({a} if a in ['POSSIBLE','IMPOSSIBLE'] else set())|({b} if b in ['POSSIBLE','IMPOSSIBLE'] else set());assert len(complete)<=1,(qid,a,b,complete)
    if a in ['POSSIBLE','IMPOSSIBLE'] and b in ['POSSIBLE','IMPOSSIBLE']:assert a==b;comparisons+=1
    elif a not in ['POSSIBLE','IMPOSSIBLE'] and b in ['POSSIBLE','IMPOSSIBLE']:new_vs_E605[b]+=1
    best[qid]=next(iter(complete)) if complete else b
dump(out/'ordinary_delayed_reference_comparison_AUDIT_DERIVED.json',dict(status='PASS_SAME_ORIGINAL_QUESTION_COMPLETED_COMPARISONS',completed_comparisons=comparisons,new_answers_vs_E605=dict(new_vs_E605),best_known_ordinary_counts=dict(collections.Counter(best.values())),best_status_by_question=best,delayed_reference_not_search_input=True))
def domain(s):return sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1))
def literal(w,s,qs):
    key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(s['unit_inventory']);assert all(type(u) is int and type(v) is str and 1<=len(v)<=s['max_codeword_length'] and set(v)<=set(s['atom_alphabet']) for u,v in key.items());words=sorted(set(map(tuple,s['plaintext_words'])));enc={}
    for i,word in enumerate(words):
        if set(word)<=set(key):enc.setdefault(''.join(key[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda raw:(len(raw),raw))) for i in enc.get(raw,[])] for g in s['observed_option_groups']];assert all(certain) and certain==w['certain_option_lexical_witness_indices'];needed={u for g in certain for option,i in g for u in words[i]}
    for word,raw in qs:assert tuple(word) in words and set(word)<=set(key) and ''.join(key[u] for u in word)==raw;needed.update(word)
    assert needed==set(key);unused=[u for u in s['unit_inventory'] if u not in key];assert w['unassigned_units']==unused and w['full_completion_count']==math.perm(domain(s)-len(key),len(unused))>0;fresh=sorted(set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw});assert len(fresh)>=len(s['unit_inventory']) and not set(''.join(key.values()))&set(fresh);assert w['fresh_singleton_UD_completion_lower_bound']==math.perm(len(fresh),len(unused)) and w['full_completion_count_is_unrestricted_positive_not_UD_count'] and w['formal_UD_partial_key'] and w['UD_fresh_singleton_family_not_all_UD_keys'];full=dict(w['one_full_formal_UD_key']);assert len(full)==len(w['one_full_formal_UD_key'])==len(set(full.values()))==len(s['unit_inventory']) and set(full)==set(s['unit_inventory']) and all(full[u]==v for u,v in key.items()) and all(full[u] in fresh for u in unused)
    for values in [list(key.values()),list(full.values())]:
        a=remainder_decision(values);b=product_decide(values);assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable'] and b['uniquely_decodable']
    return len(key)
summary=load(out/'UD/summary.json');assert not summary['halt'];counts=collections.Counter();outcomes={};indices={};positive=0;stronger_negatives=0;projections=[];kind_counts={}
for index,path in enumerate(summary['decision_paths']):
    row=load(path);q=questions[index];mid=q['model_id'];s=models[mid];r=row['result'];status=r['status'];assert row['question_id']==q['question_id'] and row['model_id']==mid and row['original_alphabet_direct_check'] and row['prior_answers_and_teacher_keys_not_parsed'] and row['ordinary_known_teacher_not_assumed_UD'];indices[mid]=indices.get(mid,0)+1;assert r['solver_check_index']==indices[mid] and r['timeout_ms']==2000 and r['resource_limit']==5000000 and r['compilation']['true_domain_size']==domain(s) and r['formal_UD_required'] and r['legacy_no_global_UD_flag_describes_ordinary_base_only'];fresh=set(s['atom_alphabet'])-{c for g in s['observed_option_groups'] for raw in g for c in raw};supported=len(fresh)>=len(s['unit_inventory'])
    if status=='UNSUPPORTED_SCOPE':assert not supported and r['witness'] is None and r['negative_certificate'] is None
    else:
        assert supported
        if status=='POSSIBLE':literal(r['witness'],s,q['positive_queries']);assert best[q['question_id']]!='IMPOSSIBLE';positive+=1
        elif status=='IMPOSSIBLE':assert r['witness'] is None and r['reason_unknown'] is None and r['negative_certificate'];stronger_negatives+=best[q['question_id']]=='POSSIBLE'
        else:assert status=='UNKNOWN_CENSORED' and r['witness'] is None and r['reason_unknown']
    outcomes[q['question_id']]=status;counts[status]+=1
    for ref in q['origin_refs']:kind_counts.setdefault(ref['experiment']+':'+ref['kind'],collections.Counter())[status]+=1;projections.append(dict(**ref,question_id=q['question_id'],model_id=mid,formal_UD_status=status,best_known_ordinary_status=best[q['question_id']],no_paired_native_UD_negative_claim=True))
assert len(outcomes)==summary['processed'] and dict(counts)==summary['counts'];notrun=questions[len(outcomes):]
for q in notrun:
    for ref in q['origin_refs']:projections.append(dict(**ref,question_id=q['question_id'],model_id=q['model_id'],formal_UD_status='NOT_RUN_E608_UD',best_known_ordinary_status=best[q['question_id']],no_paired_native_UD_negative_claim=True))
assert len(projections)==538;savegz(out/'UD/origin_projections_AUDIT_DERIVED.jsonl.gz',projections);profiles=[]
for proposal in load('results/E602/v1/proposals.json'):
    rows=[r for r in projections if r['experiment']=='E602' and r['proposal_id']==proposal['proposal_id']];assert len(rows)==32;profiles.append(dict(proposal_id=proposal['proposal_id'],view=proposal['identity']['view'],formal_UD_counts=dict(collections.Counter(r['formal_UD_status'] for r in rows)),ordinary_best_counts=dict(collections.Counter(r['best_known_ordinary_status'] for r in rows)),not_a_language_score=True))
dump(out/'UD/proposal_profiles_AUDIT_DERIVED.json',profiles);runtime=load(out/'runtime_provenance.json');assert runtime['version']=='5.1.0' and runtime['function_pointer_OS_module_resolution'] and runtime['all_installed_files_freshly_verified'] and runtime['native_path'].startswith('environments/E582_z3_5_1_0/site-packages/') and sha(runtime['native_path'])==runtime['native_sha256'];assert 'Ran 37 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_compact_native_UD_audit.json',dict(status='pass_original_compact_native_and_formal_UD_literal_audit',P1=True,P2=True,P3=True,P4=True,P5=True,ordinary_counts=base_audit['counts'],UD_counts=dict(counts),ordinary_processed=base_audit['questions'],UD_processed=len(outcomes),registered_questions=1024,origin_refs_per_phase=538,UD_origin_counts_by_kind={k:dict(v) for k,v in kind_counts.items()},full_formal_UD_positive_keys=positive,ordinary_possible_but_UD_impossible_questions=stronger_negatives,completed_E605_comparisons=comparisons,new_answers_vs_E605=dict(new_vs_E605),all_questions_processed=base_audit['all_questions_processed'] and len(outcomes)==512,unsupported_not_negative=True,no_dictionary_compiler_or_solver_import=True,seconds=time.monotonic()-start,no_language_translation_or_physical_glyph_claim=True));print(dict(status='AUDITED',ordinary=base_audit['counts'],UD=dict(counts),ordinary_possible_UD_impossible=stronger_negatives,completed_reference_comparisons=comparisons))
