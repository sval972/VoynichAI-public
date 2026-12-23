from pathlib import Path
import sys,json,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.complete_decision_domains import summarize
for p in ['data/metadata/E589_preregistration.json','data/metadata/E589_input_freeze.json','data/metadata/E589_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E589_PARTIAL_SUPPORT_KNOWN_TRANSFER');out=Path('results/E589/v1');models=load(out/'models.json');by_name={m['model_name']:m for m in models};queries=load(out/'queries.json');expected_queries=[];expected_models=[]
for old in load('results/E581/v1/models.json'):
    pack=load(old['input_path']);name='KNOWN_'+old['model_name'];expected_models.append(dict(model_name=name,population='KNOWN',source_model=old['model_name'],spec=pack['model']))
    for q in pack['queries']:expected_queries.append(dict(query_id=len(expected_queries),model_name=name,population='KNOWN',source_query_id=q['query_id'],kind=q['kind'],constraints=q['constraints']))
for spec in load('results/E585/v1/models.json'):expected_models.append(dict(model_name='LARGER_'+spec['model_name'],population='LARGER',source_model=spec['model_name'],spec=spec))
for q in load('results/E585/v1/queries.json'):expected_queries.append(dict(query_id=len(expected_queries),model_name='LARGER_'+q['model_name'],population='LARGER',source_query_id=q['query_id'],kind=q['kind'],constraints=q['constraints'],indices=q['indices']))
assert expected_queries==queries and expected_models==models and len(queries)==14708;known={};old_large={}
for path in load('results/E581/v1/summary.json')['decision_batches']:
    for row in load(path):known[(row['model_name'],row['query_id'])]=row['result']['status']
for engine in ['LAZY','SMT']:
    old_large[engine]={}
    for path in load('results/E585/v1/'+engine+'/summary.json')['decision_batches']:
        for row in load(path):old_large[engine][row['query_id']]=row['result']['status']
compilations={r['model_name']:r for r in [json.loads(line) for line in (out/'compilations.jsonl').read_text(encoding='utf8').splitlines()]};summary=load(out/'summary.json');records={};counts=collections.Counter();by_population=collections.defaultdict(collections.Counter);positive=0;known_agree=0;large_prior_confirmation=0;large_new_decisions=0;actuals={r['model_name']:dict(r['actual_key']) for r in load('results/E585/v1/audit_truth.json')}
for path in summary['decision_batches']:
    for row in load(path):
        i=row['query_id'];assert i not in records;records[i]=row;r=row['result'];q=queries[i];assert row['model_name']==q['model_name'];m=by_name[q['model_name']];spec=m['spec'];counts[r['status']]+=1;by_population[q['population']][r['status']]+=1;c=compilations[q['model_name']];assert r['compilation']==c['compilation'];alphabet=set(spec['atom_alphabet']);domain=sum(len(alphabet)**n for n in range(1,spec['max_codeword_length']+1));assert domain==c['compilation']['true_domain_size']
        if q['population']=='KNOWN':
            prior=known[(m['source_model'],q['source_query_id'])]
            if r['status']!='UNKNOWN_CENSORED':assert r['status']==prior;known_agree+=1
        else:
            old=[old_large[e].get(q['source_query_id']) for e in ['LAZY','SMT']];complete=[s for s in old if s in ['POSSIBLE','IMPOSSIBLE']]
            if r['status']!='UNKNOWN_CENSORED':
                if any(s!=r['status'] for s in complete):dump(out/'complete_decision_disagreement.json',dict(query=q,new=row,old=old));raise AssertionError('Complete old/new disagreement; halt dependent research')
                if complete:large_prior_confirmation+=1
                else:large_new_decisions+=1
            if not spec['is_negative']:
                key=actuals[m['source_model']]
                if all(''.join(key[u] for u in word)==raw for word,raw in q['constraints']):assert r['status']!='IMPOSSIBLE'
        if r['status']=='POSSIBLE':
            positive+=1;w=r['witness'];key=dict(w['bindings']);active={u for word in spec['plaintext_words'] for u in word};assert set(key)<=active and len(key)==len(w['bindings']) and len(set(key.values()))==len(key);assert all(value in c['literal_pool'] and 1<=len(value)<=spec['max_codeword_length'] and set(value)<=alphabet for value in key.values());words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));certain=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert all(set(word)<=set(key) and ''.join(key[u] for u in word)==raw for word,raw in q['constraints']);assert w['unassigned_units']==[u for u in spec['unit_inventory'] if u not in key] and w['full_completion_count']==math.perm(domain-len(key),len(spec['unit_inventory'])-len(key));assert w['anonymous_active_units_omitted']==sorted(active-set(key))
        elif r['status']=='IMPOSSIBLE':assert r['witness'] is None and r['negative_certificate'] and c['compilation']['status']=='COMPLETE'
        else:assert r['status']=='UNKNOWN_CENSORED' and r['witness'] is None and r['reason_unknown']
assert sorted(records)==list(range(summary['queries'])) and all(counts[k]==summary['counts'][k] for k in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']);large_queries={q['source_query_id']:q for q in queries if q['population']=='LARGER'};marginal_lookup={};domains=[]
for q in large_queries.values():
    if q['kind']=='MARGINAL':marginal_lookup[(q['model_name'],*q['indices'])]=q['query_id']
for m in models:
    if m['population']!='LARGER' or m['spec']['is_negative']:continue
    spec=m['spec'];name=m['model_name'];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));actual=actuals[m['source_model']];rows=[]
    for ri,raw in enumerate(raws):
        statuses=[records.get(marginal_lookup[(name,ri,wi)],{}).get('result',{}).get('status') for wi in range(16)];d=summarize(statuses);true=[wi for wi,word in enumerate(words) if ''.join(actual[u] for u in word)==raw];assert true and d['status']!='EMPTY_IN_COMPLETE_DECISION_SET'
        if d['status']=='UNIQUE_IN_COMPLETE_DECISION_SET':assert d['possible_indices'][0] in true
        rows.append(dict(raw_type=raw,actual_code_compatible=true,domain=d))
    domains.append(dict(model=m['source_model'],observed_types=len(raws),domains=rows,domain_status_counts=dict(collections.Counter(r['domain']['status'] for r in rows))))
edges=0
for encoder in ['SUFFIX','AMBIGUOUS']:
    for a,b in [(4,8),(8,16)]:
        oldname='LARGER_'+encoder+'_n'+str(a).zfill(2);newname='LARGER_'+encoder+'_n'+str(b).zfill(2);oldraw=sorted(set(by_name[oldname]['spec']['observed_occurrences']));newraw=sorted(set(by_name[newname]['spec']['observed_occurrences']));assert set(oldraw)<=set(newraw)
        for ri,raw in enumerate(oldraw):
            for wi in range(16):
                old=records.get(marginal_lookup[(oldname,ri,wi)],{}).get('result',{}).get('status');new=records.get(marginal_lookup[(newname,newraw.index(raw),wi)],{}).get('result',{}).get('status');assert not(old=='IMPOSSIBLE' and new=='POSSIBLE');edges+=1
coupling=collections.Counter();pair_completed=collections.Counter()
for q in large_queries.values():
    if q['kind'] not in ['DIFFERENT_TYPES','REPEATED_TYPE']:continue
    status=records.get(q['query_id'],{}).get('result',{}).get('status');spec=by_name[q['model_name']]['spec'];words=sorted(set(map(tuple,spec['plaintext_words'])));raws=sorted(set(spec['observed_occurrences']));marg=[records.get(marginal_lookup[(q['model_name'],raws.index(raw),words.index(tuple(word)))],{}).get('result',{}).get('status') for word,raw in q['constraints']]
    if status in ['POSSIBLE','IMPOSSIBLE']:pair_completed[q['kind']]+=1
    if status=='POSSIBLE':assert 'IMPOSSIBLE' not in marg
    if status=='IMPOSSIBLE' and marg==['POSSIBLE','POSSIBLE']:assert q['constraints'][0]!=q['constraints'][1];coupling[q['kind']]+=1
negative=[]
for q in large_queries.values():
    if q['kind']=='NEGATIVE_BASE':
        spec=by_name[q['model_name']]['spec'];assert '0' in spec['observed_occurrences'] and all(len(w)>=2 for w in spec['plaintext_words']);negative.append(dict(model=q['model_name'],result=records.get(q['query_id'],{}).get('result',{}).get('status'),certificate='ONE_ATOM_SHORTER_THAN_ANY_NONEMPTY_ENCODING'))
assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_known_support_audit.json',dict(status='audited_partial_support_known_transfer',P1=True,P2=True,P3=True,P4=True,P5=True,P6=True,queries_processed=len(records),queries_registered=14708,counts=dict(counts),population_counts={k:dict(v) for k,v in by_population.items()},known_completed_agreements=known_agree,larger_completed_with_prior_confirmation=large_prior_confirmation,larger_new_completed_without_prior_answer=large_new_decisions,positive_literal_certificates=positive,all_queries_complete=len(records)==14708 and counts['UNKNOWN_CENSORED']==0,larger_domains=domains,monotonic_edge_definitions=edges,pairs_completed=dict(pair_completed),marginally_possible_jointly_impossible=dict(coupling),negative_controls=negative,old_results_unmodified=True,no_solver_compiler_or_lazy_import=True,no_native_or_translation_claim=True));print(dict(status='AUDITED',queries=len(records),counts=dict(counts),known_agreements=known_agree,larger_new=large_new_decisions,domains=[dict(model=d['model'],counts=d['domain_status_counts']) for d in domains]))
comparison=collections.Counter()
for path in load('results/E587/v1/summary.json')['decision_batches']:
    for prior in load(path):
        current=records.get(prior['query_id']);old=prior['result']['status'];new=current['result']['status'] if current else 'NOT_RUN'
        if old in ['POSSIBLE','IMPOSSIBLE'] and new in ['POSSIBLE','IMPOSSIBLE']:assert old==new;comparison['complete_agreements']+=1
        elif old=='UNKNOWN_CENSORED' and new in ['POSSIBLE','IMPOSSIBLE']:comparison['resolved_old_unknown_'+new]+=1
        else:comparison['other']+=1
dump(out/'E587_comparison.json',dict(status='pass_no_complete_disagreements',counts=dict(comparison)))
