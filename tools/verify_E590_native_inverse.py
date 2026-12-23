from pathlib import Path
import sys,json,math,collections,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for p in ['data/metadata/E590_preregistration.json','data/metadata/E590_input_freeze.json','data/metadata/E590_output_freeze.json']:verify_bindings(load(p)['bindings'])
check_guard('E590_NATIVE_INVERSE_FEASIBILITY');out=Path('results/E590/v1');lexica=load(out/'lexica.json');alphabets=load(out/'alphabets.json');models=load(out/'models.json');cells=load(out/'native_cells.json');truth=load(out/'control_truth_AUDIT_ONLY.json');old_inputs=load('results/E501/v1/inputs.json');old_cells=load('results/E501/v1/source_table_cells.json');relations=load('results/E413/v1/source_relations.json');original_voc=load('results/E377/v1/fitting_vocabularies.json');old_truth={r['case_id']:r for r in load('results/E377/v1/source_truth.json')};summary=load(out/'summary.json');assert not summary['halt']
for view,rows in original_voc.items():
    words=[r['word'] for r in rows];symbols=sorted(set(''.join(words)));assert lexica[view]==dict(words=words,unit_symbols=symbols,unit_inventory=list(range(len(symbols))),plaintext_words=[[symbols.index(c) for c in w] for w in words]) and len(words)==len(set(words))
for row in relations:
    raw_lines=Path(row['source']).read_text(encoding='utf-8-sig').splitlines();parsed=[dict(code=line.split()[0],spelling=line.split()[1],source_line=n) for n,line in enumerate(raw_lines[4:],5) if line.strip()];assert parsed==row['all_rules']
    labels=sorted(r['code'] for r in row['all_rules']);atoms=[chr(0xe000+i) for i in range(len(labels))];assert len(labels)==len(set(labels)) and len(labels)==(242 if row['source'].endswith('STA-Eva_def.bit') else 59);assert alphabets[row['source']]==dict(formal_labels=labels,atom_alphabet=atoms,label_to_atom=dict(zip(labels,atoms)))
assert len(cells)==512 and len(truth)==16 and [r['model_id'] for r in models]==['M'+str(i).zfill(4) for i in range(len(models))];model_by_id={r['model_id']:r for r in models};expected=[];unique_inputs={}
def expect_model(source,view,raw,bound,population):
    identity=dict(source=source,view=view,observed_occurrences=raw,max_codeword_length=bound);digest=hashlib.sha256(json.dumps(identity,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')).hexdigest()
    if digest not in unique_inputs:
        mid='M'+str(len(unique_inputs)).zfill(4);unique_inputs[digest]=mid;expected.append(dict(model_id=mid,population=population,identity=identity,identity_sha256=digest))
    return unique_inputs[digest]
expected_truth=[]
for relation in relations:
    source=relation['source'];a=alphabets[source]
    for view,rows in original_voc.items():
        words=old_truth[view+'_00']['selected_plain_words'];lex=lexica[view];symbols=lex['unit_symbols'];atoms=a['atom_alphabet']
        for mixed in [False,True]:
            special=min(set(''.join(words))) if mixed else None;key={i:atoms[i] for i in range(len(symbols))}
            if mixed:key[symbols.index(special)]=atoms[len(symbols)]+key[symbols.index(special)]
            raw=[''.join(key[symbols.index(c)] for c in w) for w in words];mid=expect_model(source,view,raw,2 if mixed else 1,'KNOWN_CONTROL');expected_truth.append(dict(model_id=mid,source=source,view=view,mode='MIXED' if mixed else 'ONE_ATOM',actual_key=[[u,key[u]] for u in sorted(key)],selected_words=words,mixed_symbol=special));assert all(w in lex['words'] for w in words) and len(set(key.values()))==len(key)
assert expected_truth==truth
for bound in [1,2]:
    for i,cell in enumerate(old_cells):
        rules={r['code']:r['spelling'] for r in next(r for r in relations if r['source']==cell['source'])['all_rules']};assert [''.join(rules[c] for c in route) for route in old_inputs[cell['input_index']]['code_routes']]==load('data/metadata/E501_preregistration.json')['queries']
        old=old_inputs[cell['input_index']];mapping=alphabets[cell['source']]['label_to_atom'];raw=[''.join(mapping[c] for c in route) for route in old['oriented_code_routes']];assert old['oriented_code_routes']==[route if cell['direction']=='FORWARD' else list(reversed(route)) for route in old['code_routes']];mid=expect_model(cell['source'],cell['view'],raw,bound,'NATIVE_TRAIN');assert cells[(bound-1)*256+i]==dict(cell_id=(bound-1)*256+i,source_cell_index=i,source_cell=cell,max_codeword_length=bound,model_id=mid)
assert expected==models
for i in range(128):
    old=load(f'results/E505/v1/input_{i:03d}.json');assert old['input_index']==i and old['status']=='COMPLETE' and not old['solutions']
compilations={r['model_id']:r for r in [json.loads(s) for s in (out/'compilations.jsonl').read_text(encoding='utf8').splitlines()]};decisions={};counts=collections.Counter();positives=0;control_status=collections.defaultdict(dict)
for path in summary['decision_paths']:
    record=load(path);mid=record['model_id'];assert mid not in decisions;decisions[mid]=record;r=record['result'];m=model_by_id[mid];identity=m['identity'];view=identity['view'];source=identity['source'];lex=lexica[view];a=alphabets[source];c=compilations[mid]['compilation'];assert r['compilation']==c and record['population']==m['population'];counts[r['status']]+=1;D=sum(len(a['atom_alphabet'])**i for i in range(1,identity['max_codeword_length']+1));assert c['true_domain_size']==D
    if m['population']=='KNOWN_CONTROL':
        t=next(t for t in truth if t['model_id']==mid);key=dict(t['actual_key']);assert all(''.join(key[lex['unit_symbols'].index(ch)] for ch in word)==raw for word,raw in zip(t['selected_words'],identity['observed_occurrences']));assert r['status']!='IMPOSSIBLE';control_status[(source,view)][t['mode']]=r['status']
    if r['status']=='POSSIBLE':
        positives+=1;w=r['witness'];key=dict(w['bindings']);assert len(key)==len(w['bindings'])==len(set(key.values())) and set(key)<=set(lex['unit_inventory']);assert all(1<=len(v)<=identity['max_codeword_length'] and set(v)<=set(a['atom_alphabet']) for v in key.values());ordered=sorted(set(map(tuple,lex['plaintext_words'])));raws=sorted(set(identity['observed_occurrences']));certain=[[i for i,word in enumerate(ordered) if set(word)<=set(key) and ''.join(key[u] for u in word)==raw] for raw in raws];assert all(certain) and certain==w['certain_lexical_witness_indices'];assert w['unassigned_units']==[u for u in lex['unit_inventory'] if u not in key] and w['full_completion_count']==math.perm(D-len(key),len(lex['unit_inventory'])-len(key));inverse={v:k for k,v in a['label_to_atom'].items()};expected_readable=dict(hypothetical_only=True,character_to_formal_labels=[[lex['unit_symbols'][u],[inverse[ch] for ch in value]] for u,value in sorted(key.items())],fully_bound_witnesses=[dict(raw_formal_labels=[inverse[ch] for ch in raw],literal_dictionary_words=[''.join(lex['unit_symbols'][u] for u in ordered[i]) for i in indices]) for raw,indices in zip(raws,certain)],not_exhaustive_reading_domains=True,not_translation=True);assert record['readable_witness']==expected_readable
        assert not(m['population']=='NATIVE_TRAIN' and identity['max_codeword_length']==1)
    elif r['status']=='IMPOSSIBLE':
        assert c['status']=='COMPLETE' and r['witness'] is None
        if r['negative_certificate']=='COMMON_DOMAIN_CAPACITY':assert D<len(lex['unit_inventory'])
        elif r['negative_certificate']=='MORE_RAW_TYPES_THAN_WORD_TYPES':assert len(set(identity['observed_occurrences']))>len(set(map(tuple,lex['plaintext_words'])))
        else:assert r['negative_certificate']=='PARTIAL_SUPPORT_BV_UNSAT' and r['native_status']=='unsat'
    else:assert r['status']=='UNKNOWN_CENSORED' and r['reason_unknown'] and r['witness'] is None
assert list(decisions)==[m['model_id'] for m in models[:len(decisions)]] and len(decisions)==summary['completed_models'] and dict(counts)==summary['counts'];native=[];cell_counts=collections.defaultdict(collections.Counter)
for cell in cells:
    m=model_by_id[cell['model_id']];identity=m['identity'];r=decisions.get(cell['model_id']);status=r['result']['status'] if r else 'NOT_RUN';cs=control_status[(identity['source'],identity['view'])];required=['ONE_ATOM']+(['MIXED'] if cell['max_codeword_length']==2 else []);flag=any(cs.get(mode)!='POSSIBLE' for mode in required);row=dict(**cell,status=status,known_control_recovery_incomplete=flag);native.append(row);cell_counts[(cell['max_codeword_length'],identity['view'])][status]+=1
dump(out/'native_cell_results.json',native);dump(out/'independent_literal_source_audit.json',dict(status='pass_literal_source_and_scope_audit',P1=True,P2=True,P3=True,P4=True,P5=True,native_cells=512,unique_models=len(models),completed_models=len(decisions),counts=dict(counts),positive_literal_certificates=positives,controls=[dict(source=source,view=view,statuses=rows) for (source,view),rows in control_status.items()],native_cell_counts=[dict(bound=bound,view=view,counts=dict(rows)) for (bound,view),rows in cell_counts.items()],all_native_mono_completed_negative=all(r['status']=='IMPOSSIBLE' for r in native if r['max_codeword_length']==1),native_negatives_not_independently_resolved_by_second_solver=True,no_packager_compiler_solver_import=True,no_language_or_translation_claim=True));print(dict(status='AUDITED',completed=len(decisions),counts=dict(counts),native=[dict(bound=b,view=v,counts=dict(r)) for (b,v),r in cell_counts.items()]))
