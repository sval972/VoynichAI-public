"""Literal source projection and independent prefix product/closure audit."""
from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E569_product_automaton_oracle import decide
for path in ['data/metadata/E597_preregistration.json','data/metadata/E597_input_freeze.json','data/metadata/E597_output_freeze.json']:verify_bindings(load(path)['bindings'])
check_guard('E597_CHOSEN_NATIVE_READABILITY');p=load('data/metadata/E597_preregistration.json');out=Path('results/E597/v1');cases=load(out/'cases.json');lexica=load('results/E590/v1/lexica.json');models={m['model_id']:m for m in load('results/E590/v1/models.json')};alphabets=load('results/E590/v1/alphabets.json');sources={s['source']:s for s in load('results/E413/v1/source_relations.json')};native=[r for r in load('results/E595/v1/native_cell_projection_AUDIT_DERIVED.json') if r['cell']['max_codeword_length']==2];by_mid={r['model_id']:r for r in native};queries=load('results/E595/v1/questions.json');summary=load(out/'summary.json');started=time.monotonic();diagnostics=[];extensions=0;oracle_counts=collections.Counter();kind_counts={}
assert len(cases)==262 and 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8')
for i,c in enumerate(cases):
    row=native[i] if i<256 else by_mid[queries[8+i-256]['model_id']];q=queries[8+i-256] if i>=256 else None;certificate=row['original_certificate'] if q is None else load(f'results/E595/v1/decisions/question_{q["question_id"]:03d}.json')['original_certificate'];mid=row['model_id'];identity=models[mid]['identity'];lex=lexica[identity['view']];key=dict(certificate['bindings']);words=sorted(set(map(tuple,lex['plaintext_words'])));equations=q['constraints'] if q else [[list(next(w for w in words if set(w)<=set(key) and ''.join(key[u] for u in w)==raw)),raw] for raw in sorted(set(identity['observed_occurrences']))];needed={u for w,raw in equations for u in w};formal={u:key[u] for u in sorted(needed)};reverse=row['cell']['source_cell']['direction']=='REVERSED_UNITS';a=alphabets[identity['source']];source=sources[identity['source']];spellings={r['code']:r['spelling'] for r in source['all_rules']};renderer={a['label_to_atom'][label]:spellings[label] for label in a['formal_labels']};rendered={u:''.join(renderer[atom] for atom in (value[::-1] if reverse else value)) for u,value in formal.items()};assert c['case_id']==i and c['model_id']==mid and c['cell']==row['cell'] and c['identity']==identity and c['selected_equations']==equations;assert c['formal_partial_key']==[[u,v] for u,v in formal.items()] and c['rendered_partial_key']==[[u,v] for u,v in rendered.items()] and c['atom_spellings']==renderer and c['original_alphabet']==a['atom_alphabet'] and c['unit_inventory']==lex['unit_inventory'] and c['unit_symbols']==lex['unit_symbols'] and c['reverse_atoms']==reverse and c['discarded_incidental_units']==sorted(set(key)-needed)
    for word,raw in equations:
        assert tuple(word) in words and ''.join(formal[u] for u in word)==raw;surface=''.join(renderer[atom] for atom in (raw[::-1] if reverse else raw));assert surface in load('data/metadata/E501_preregistration.json')['queries'];assert ''.join(rendered[u] for u in (word[::-1] if reverse else word))==surface
def audit_layer(key,d):
    aliases={}
    for u,v in sorted(key.items()):aliases.setdefault(v,[]).append(u)
    expected=[dict(value=v,units=us) for v,us in sorted(aliases.items()) if len(us)>1]
    if expected:
        assert d['status']=='COMPLETE' and d['uniquely_decodable'] is False and d['alias_collisions']==expected and d['remainder'] is None;pair=expected[0];return dict(status='CONFIRMED_ALIAS',collision=dict(text=pair['value'],left_units=[pair['units'][0]],right_units=[pair['units'][1]]))
    assert not d['alias_collisions'];r=d['remainder'];assert d['status']==r['status'] and d['uniquely_decodable']==r['uniquely_decodable'];oracle=decide(list(key.values()),p['product_states']);oracle_counts[oracle['status']]+=1
    if oracle['status']=='COMPLETE' and r['status']=='COMPLETE':assert oracle['uniquely_decodable']==r['uniquely_decodable']
    if r['uniquely_decodable'] is True:
        reach=set(r['reachable_remainders']);values=set(key.values());initial={b[len(a):] for a in values for b in values if a!=b and b.startswith(a)};assert initial<=reach and not(reach & values) and '' not in reach
        for residual in reach:
            for v in values:
                if residual.startswith(v):assert residual[len(v):] in reach
                if v.startswith(residual):assert v[len(residual):] in reach
    collision=None
    if oracle['status']=='COMPLETE' and oracle['uniquely_decodable'] is False:
        coll=oracle['collision'];reverse={v:u for u,v in key.items()};left=[reverse[v] for v in coll['left_codewords']];right=[reverse[v] for v in coll['right_codewords']];assert left!=right and ''.join(key[u] for u in left)==''.join(key[u] for u in right)==coll['text'];collision=dict(text=coll['text'],left_units=left,right_units=right)
    return dict(status='CONFIRMED_PRODUCT' if oracle['status']=='COMPLETE' else 'PRODUCT_CENSORED_UD_CLOSURE_CHECKED' if r['uniquely_decodable'] else 'PRODUCT_CENSORED_NEGATIVE_UNCONFIRMED',oracle=oracle,collision=collision)
for n,path in enumerate(summary['decision_paths']):
    if time.monotonic()-started>=p['max_seconds']:break
    c=cases[n];r=load(path);assert r['case_id']==n and r['kind']==c['kind'] and r['model_id']==c['model_id'];formal=dict(c['formal_partial_key']);rendered=dict(c['rendered_partial_key']);f=audit_layer(formal,r['formal']);s=audit_layer(rendered,r['rendered']);ext=r['formal_full_extension'];full_audit=None
    if ext['status']=='CONCRETE_FORMAL_UD_EXTENSION':
        full=dict(ext['bindings']);assert len(full)==len(c['unit_inventory'])==len(set(full.values())) and set(full)==set(c['unit_inventory']);assert all(1<=len(v)<=2 and set(v)<=set(c['original_alphabet']) for v in full.values()) and all(full[u]==v for u,v in formal.items());fresh=[atom for atom in c['original_alphabet'] if atom not in set(''.join(formal.values()))];unused=[u for u in c['unit_inventory'] if u not in formal];assert ext['added_bindings']==[[u,atom] for u,atom in zip(unused,fresh)]
        for word,raw in c['selected_equations']:assert ''.join(full[u] for u in word)==raw
        oracle=decide(list(full.values()),p['product_states']);assert oracle['status']=='COMPLETE' and oracle['uniquely_decodable'] is True;extensions+=1;full_audit=oracle
    else:assert ext['bindings'] is None and ext['status'] in ['PARTIAL_CODE_NOT_PROVED_UD','INSUFFICIENT_FRESH_SINGLETONS']
    for layer,d in [('formal',r['formal']),('rendered',r['rendered'])]:kind_counts.setdefault(c['kind']+'|'+layer,collections.Counter())[str(d['uniquely_decodable'])]+=1
    diagnostics.append(dict(case_id=n,model_id=c['model_id'],formal=f,rendered=s,formal_extension_product=full_audit));dump(out/'independent_audit_progress.json',dict(processed=len(diagnostics),registered=262,seconds=time.monotonic()-started))
assert {k:dict(v) for k,v in kind_counts.items()}==summary['by_kind_and_layer'] if len(diagnostics)==summary['processed'] else True
dump(out/'independent_layer_diagnostics.json',diagnostics);complete=len(diagnostics)==summary['processed']==262;negatives_confirmed=all(d[layer]['status']!='PRODUCT_CENSORED_NEGATIVE_UNCONFIRMED' for d in diagnostics for layer in ['formal','rendered']);dump(out/'independent_readability_audit.json',dict(status='pass_complete_literal_and_layered_readability_audit' if complete and negatives_confirmed else 'PARTIAL_READABILITY_AUDIT',P1=True,P2=True,P3=complete and negatives_confirmed,P4=complete,P5=True,registered=262,processed=len(diagnostics),complete=complete,formal_UD_full_extensions_confirmed=extensions,product_statuses=dict(oracle_counts),by_kind_and_layer={k:dict(v) for k,v in kind_counts.items()},no_production_projection_render_remainder_import=True,qualified_E569_product_oracle_reuse_disclosed=True,no_native_key_family_or_language_exclusion=True));print(dict(status='AUDITED',complete=complete,counts={k:dict(v) for k,v in kind_counts.items()},extensions=extensions,products=dict(oracle_counts)))
