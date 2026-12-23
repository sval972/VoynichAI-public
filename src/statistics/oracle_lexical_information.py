"""Explicit oracle information for CONTROLablations, never native evidence."""
def lexical_information(learning,source_words,resource):
    lex=set(resource)
    if len(lex)!=len(resource):raise ValueError('Exact unique resource')
    if [r['word_id'] for r in learning]!=list(range(len(learning))):raise ValueError('Preserve contiguous original type IDs')
    seen_refs=set();rows=[];inside=[];outside=[];outside_occurrences=0
    for r in learning:
        if not r['units'] or not r['source_sequence_indices']:raise ValueError('Nonempty type and original references')
        refs=r['source_sequence_indices']
        if len(refs)!=len(set(refs)) or seen_refs&set(refs):raise ValueError('Duplicate source occurrence')
        seen_refs.update(refs);words={source_words[i] for i in refs}
        if len(words)!=1:raise ValueError('One literal control sign sequence has inconsistent source meanings')
        word=next(iter(words));present=word in lex
        (inside if present else outside).append(r['word_id'])
        if not present:outside_occurrences+=len(refs)
        rows.append(dict(word_id=r['word_id'],source_sequence_indices=refs,plaintext_word_AUDIT_ONLY=word,in_resource=present))
    return dict(missing_type_budget=len(outside),in_resource_word_ids=inside,outside_word_ids=outside,
        native_word_types=len(learning),source_occurrences=len(seen_refs),outside_occurrences=outside_occurrences,
        oracle_rows_AUDIT_ONLY=rows,not_available_for_native_decipherment=True)

def make_information_case(base,arm,info):
    if arm not in ['COUNT_ONLY','MEMBERSHIP_ORACLE']:raise ValueError('Fixed information arm')
    if info['native_word_types']!=base['learning_word_types']:raise ValueError('Original type membership changed')
    ids=list(range(info['native_word_types']))
    return dict(case_id=base['case_id']+'_'+arm,base_case_id=base['case_id'],control_id=base['control_id'],
        seed_clues=base['seed_clues'],arm=arm,seed_bindings=base['seed_bindings'],unit_inventory=base['unit_inventory'],
        alphabet=base['alphabet'],max_expansion=base['max_expansion'],dictionary_path=base['dictionary_path'],
        learning_path=base['learning_path'],learning_word_types=base['learning_word_types'],
        omission_budget=info['missing_type_budget'] if arm=='COUNT_ONLY' else None,
        lexical_constraint_word_ids=ids if arm=='COUNT_ONLY' else info['in_resource_word_ids'],
        lexically_unconstrained_word_ids=[] if arm=='COUNT_ONLY' else info['outside_word_ids'],
        oracle_information_supplied=True,paired_word_labels_and_teacher_values_omitted=True)

