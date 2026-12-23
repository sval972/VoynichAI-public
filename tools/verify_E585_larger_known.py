from pathlib import Path
import sys,math,unicodedata,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E585_independent_design_audit import reconstruct,query_identities
from src.statistics.exact_decision_consensus import compare,domain_summary
for p in ['data/metadata/E585_preregistration.json','data/metadata/E585_input_freeze.json','data/metadata/E585_output_freeze.json']:verify_bindings(load(p)['bindings'])
for tag in ['E585_LARGER_KNOWN_LAZY','E585_LARGER_KNOWN_SMT']:check_guard(tag)
out=Path('results/E585/v1');source=load('results/E498/v1/case_0.json')['input']['actual_plaintext'];prefix=[r['index'] for r in load('results/E577/v1/prospective_candidate.json')['candidate']['selected_rows']];design=reconstruct(source,prefix);selection=load(out/'selection.json');assert design['selection']==selection['selection'] and design['unit_labels']==selection['unit_labels'] and design['unit_words']==selection['unit_words'];assert selection['synthetic_unused_slots']==list(range(len(design['unit_labels']),32)) and selection['unicode_version']==unicodedata.unidata_version;models=load(out/'models.json');assert models==design['models'] and load(out/'audit_truth.json')==design['truth'];by_name={m['model_name']:m for m in models};queries=load(out/'queries.json');identities=query_identities(models);assert len(queries)==len(identities)<=1928
for i,(q,identity) in enumerate(zip(queries,identities)):
    assert q['query_id']==i and (q['model_name'],q['kind'],tuple(q['indices']) if q['indices'] is not None else None)==identity;model=by_name[q['model_name']];words=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']));kind=q['kind']
    if kind in ['BASE','NEGATIVE_BASE']:expected=[]
    elif kind=='MARGINAL':ri,wi=q['indices'];expected=[[list(words[wi]),raws[ri]]]
    else:
        wi,wj=q['indices'];pair=raws[:2] if kind=='DIFFERENT_TYPES' else [raws[0],raws[0]];expected=[[list(words[wi]),pair[0]],[list(words[wj]),pair[1]]]
    assert q['constraints']==expected
records={};engine_summaries={};positive_checked=0;actual_compatible_counts=collections.Counter()
for engine in ['LAZY','SMT']:
    summary=load(out/engine/'summary.json');engine_summaries[engine]=summary;rows={};counts=collections.Counter()
    for path in summary['decision_batches']:
        for row in load(path):
            i=row['query_id'];assert i not in rows;rows[i]=row;q=queries[i];assert row['model_name']==q['model_name'];model=by_name[q['model_name']];result=row['result'];status=result['status'];counts[status]+=1;codes=design['codebooks'][model['encoder']];actual_compatible=not model['is_negative'] and all(''.join(codes[u] for u in word)==raw for word,raw in q['constraints'])
            if actual_compatible:assert status!='IMPOSSIBLE';actual_compatible_counts[(engine,status)]+=1
            if status=='POSSIBLE':
                positive_checked+=1;w=result['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings']) and set(key)<=set(range(32)) and len(set(key.values()))==len(key);assert all(1<=len(v)<=8 and set(v)<=set('01') for v in key.values());words=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']));certain=[[j for j,word in enumerate(words) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert all(set(word)<=set(key) and ''.join(key[u] for u in word)==raw for word,raw in q['constraints']);assert w['unassigned_units']==[u for u in range(32) if u not in key] and w['full_completion_count']==math.perm(510-len(key),32-len(key));assert not model['is_negative']
            elif status=='IMPOSSIBLE':assert result['witness'] is None and result['negative_certificate']
            else:
                assert status=='UNKNOWN_CENSORED' and result['witness'] is None
                if engine=='SMT':assert result['native_status']=='unknown' and result['reason_unknown']
                else:assert result['stop_reason'] in ['NODE_CAP','STATE_CAP']
    assert sorted(rows)==list(range(summary['queries'])) and summary['registered']==len(queries) and all(counts[k]==summary['counts'][k] for k in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED']);records[engine]=rows
consensus={};confirmed=collections.Counter();single=collections.Counter();marginal_index={}
for q in queries:
    i=q['query_id'];left=records['LAZY'].get(i,{}).get('result',{}).get('status');right=records['SMT'].get(i,{}).get('result',{}).get('status')
    if left in ['POSSIBLE','IMPOSSIBLE'] and right in ['POSSIBLE','IMPOSSIBLE'] and left!=right:
        dump(out/'complete_decision_disagreement.json',dict(query=q,model=by_name[q['model_name']],lazy=records['LAZY'][i],smt=records['SMT'][i]));raise AssertionError('Independent completed decisions disagree; halt dependent research')
    consensus[i]=compare(left,right);confirmed[consensus[i]['status']]+=1
    if consensus[i]['single_method_decision']:single[consensus[i]['single_method_decision']]+=1
    if q['kind']=='MARGINAL':marginal_index[(q['model_name'],*q['indices'])]=i
model_domains=[]
for model in models:
    if model['is_negative']:continue
    name=model['model_name'];words=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']));codes=design['codebooks'][model['encoder']];rows=[]
    for ri,raw in enumerate(raws):
        domain=domain_summary([consensus[marginal_index[(name,ri,wi)]] for wi in range(16)]);actual=[wi for wi,w in enumerate(words) if ''.join(codes[u] for u in w)==raw];assert actual;assert domain['status']!='EMPTY_CONFIRMED'
        if domain['status']=='SINGLETON_CONFIRMED':assert domain['confirmed_possible_indices'][0] in actual
        rows.append(dict(raw_type=raw,actual_code_compatible_indices=actual,domain=domain))
    model_domains.append(dict(model=name,observed_types=len(raws),domains=rows,domain_status_counts=dict(collections.Counter(r['domain']['status'] for r in rows))))
monotonic_edges=0
for encoder in ['SUFFIX','AMBIGUOUS']:
    for oldlevel,newlevel in [(4,8),(8,16)]:
        old=by_name[encoder+'_n'+str(oldlevel).zfill(2)];new=by_name[encoder+'_n'+str(newlevel).zfill(2)];oldraw=sorted(set(old['observed_occurrences']));newraw=sorted(set(new['observed_occurrences']));assert set(oldraw)<=set(newraw)
        for ri,raw in enumerate(oldraw):
            for wi in range(16):
                a=marginal_index[(old['model_name'],ri,wi)];b=marginal_index[(new['model_name'],newraw.index(raw),wi)];monotonic_edges+=1
                for engine in ['LAZY','SMT']:
                    sa=records[engine].get(a,{}).get('result',{}).get('status');sb=records[engine].get(b,{}).get('result',{}).get('status');assert not(sa=='IMPOSSIBLE' and sb=='POSSIBLE')
pair_counterexamples=collections.Counter();pair_confirmed=collections.Counter()
for q in queries:
    if q['kind'] not in ['DIFFERENT_TYPES','REPEATED_TYPE']:continue
    status=consensus[q['query_id']]['status'];model=by_name[q['model_name']];words=sorted(set(map(tuple,model['plaintext_words'])));raws=sorted(set(model['observed_occurrences']));marginals=[consensus[marginal_index[(q['model_name'],raws.index(raw),words.index(tuple(word)))]]['status'] for word,raw in q['constraints']]
    if status in ['POSSIBLE','IMPOSSIBLE']:pair_confirmed[q['kind']]+=1
    if status=='POSSIBLE':assert 'IMPOSSIBLE' not in marginals
    if status=='IMPOSSIBLE' and marginals==['POSSIBLE','POSSIBLE']:
        assert q['constraints'][0]!=q['constraints'][1];pair_counterexamples[q['kind']]+=1
negative_controls=[]
for q in queries:
    if q['kind']=='NEGATIVE_BASE':
        model=by_name[q['model_name']];assert '0' in model['observed_occurrences'] and all(len(w)>=2 for w in model['plaintext_words']);negative_controls.append(dict(model=q['model_name'],certificate='ONE_ATOM_SHORTER_THAN_ANY_NONEMPTY_ENCODING',consensus=consensus[q['query_id']]))
assert 'Ran 18 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_larger_known_audit.json',dict(status='audited_larger_known_evidence_ladder',P1=True,P2=True,P3=True,P4=True,P5=True,P6=True,registered_queries=len(queries),selection_indices=[r['index'] for r in design['selection']],active_source_units=len(design['unit_labels']),fixed_inventory=32,engine_processed={e:s['queries'] for e,s in engine_summaries.items()},engine_counts={e:s['counts'] for e,s in engine_summaries.items()},positive_witnesses_directly_checked=positive_checked,consensus_counts=dict(confirmed),single_method_completed=dict(single),monotonic_edges=monotonic_edges,model_domains=model_domains,pair_confirmed=dict(pair_confirmed),marginally_possible_jointly_impossible=dict(pair_counterexamples),negative_controls=negative_controls,no_native_or_sentence_claim=True));print(dict(status='AUDITED',queries=len(queries),engines={e:s['counts'] for e,s in engine_summaries.items()},consensus=dict(confirmed),model_domain_counts=[dict(model=r['model'],counts=r['domain_status_counts']) for r in model_domains]))
