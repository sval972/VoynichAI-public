def specifications():
    out=[]
    def add(label,source,path,expected,description,operation='value'):
        out.append(dict(id='C'+str(1252+len(out)),label=label,source=source,path=path,expected=expected,description=description,operation=operation))
    s='results/E743/v1/independent_audit.json'
    for label,path,value,desc in [('ALPHABET',['alphabet_units'],52,'Supplied literal unit alphabet'),('ACTIVE',['active_units'],51,'Active units in finite presentation'),('TYPES',['word_types'],2257,'Exposed TRAIN word-type oracle'),('RULES',['rule_triples_with_multiplicity'],1468,'Supplied literal rule triples with multiplicity')]:add(label,s,path,value,desc)
    add('PRESENTATION_ORDER',s,['exact_full_presentation_group_order'],1,'Exact finite presentation group order','integer_string')
    s='results/E745/v1/pruning/summary.json';add('PAIRS_BEFORE',s,['initial_domain_pairs'],988,'E745 initial label/unit pairs');add('PAIRS_AFTER',s,['domain_pairs'],850,'E745 certified fixed-point label/unit pairs')
    for arm,prefix in [('base','BASE'),('filtered','FILTERED')]:
        s='results/E745/v1/'+arm+'/root_summary.json';add(prefix+'_ROOT',s,['distinct_children'],5052 if arm=='base' else 4822,'E745 '+arm+' full-root distinct children')
        s='results/E745/v1/'+arm+'/summary.json';add(prefix+'_EXPANDED',s,['expanded_states'],4883 if arm=='base' else 5151,'E745 '+arm+' expanded states');add(prefix+'_KEY_LOWER',s,['valid_key_count_lower_bound'],0,'E745 '+arm+' accepted-key lower bound under censor')
    s='results/E745/v1/base/summary.json';add('STATE_CAP',s,['states'],10000,'E745 retained assignment states at state cap')
    s='results/E746/v1/independent_audit.json'
    for label,path,value,desc in [('TINY_MAPS',['full_injective_assignments_checked'],35,'E746 exhaustive injective maps'),('TINY_KEYS',['valid_reference_keys'],12,'E746 valid reference keys'),('CHECKED_PROOFS',['proofs_checked'],58,'E746 independently checked solver answers including censors')]:add(label,s,path,value,desc)
    s='results/E749/v1/independent_audit.json'
    for label,path,value,desc in [('FRESH_UNITS',['unit_length'],41,'E749 fresh constructed target length'),('FRESH_LABELS',['visible_symbols'],17,'E749 fresh target distinct anonymous labels'),('GRAPH_EDGES',['complete_relaxed_edges'],348543,'E749 first complete uniform-domain graph edges'),('CNF_VARIABLES',['CNF_variables'],350708,'E749 Boolean variables'),('CNF_CLAUSES',['CNF_clauses'],2216011,'E749 Boolean clauses'),('CANDIDATE_STEPS',['candidate_original_word_rule_witness_edges'],23,'E749 independently checked nonreference candidate witness edges'),('REFERENCE_STEPS',['reference_original_word_rule_witness_edges'],7,'E749 independently checked reference witness edges'),('KEY_LOWER',['distinct_key_count_lower_bound'],2,'E749 certified distinct visible-key lower bound')]:add(label,s,path,value,desc)
    add('REFERENCE_ANALYSES',s,['known_inverse_analyses'],24,'E749 known literal-stream labelled analyses','integer_string')
    s='results/E749/v1/unknown/summary.json';add('SOLVER_CALLS',s,['solver_calls'],1,'E749 registered hidden-key solver calls');add('FOUND_CANDIDATES',s,['complete_candidate_keys'],1,'E749 first complete hidden-key candidate')
    assert len(out)==28 and len({r['label'] for r in out})==28
    return out
