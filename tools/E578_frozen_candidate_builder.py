"""Package the exact E577 candidate without another selection decision."""
def build_candidate(candidate,codebooks):
    if candidate['max_units']!=3 or len(candidate['selected_rows'])!=4:raise ValueError('Exact frozen four-word three-unit candidate required')
    selected=candidate['selected_rows'];labels=candidate['active_units']
    if labels!=sorted({u for row in selected for u in row['units']}) or len(labels)!=8:raise ValueError('Exact eight-unit candidate required')
    if len({row['literal_word'] for row in selected})!=4 or any(not 2<=len(row['units'])<=3 or ''.join(row['units'])!=row['literal_word'] for row in selected):raise ValueError('Literal distinct candidate word types required')
    words=[[labels.index(u) for u in row['units']] for row in selected];cases=[];truth=[]
    for name,bindings in codebooks:
        key=dict(bindings)
        if len(bindings)!=8 or set(key)!=set(range(8)) or len(set(key.values()))!=8 or any(not v or len(v)>7 or set(v)-set('01') for v in key.values()):raise ValueError('Exact injective eight-entry binary codebook required')
        raw=sorted({''.join(key[u] for u in w) for w in words[:3]});raw+=raw[:1]
        for count,arm in [(3,'THREE_WORD_LEXICON'),(4,'ADD_UNUSED_FOURTH')]:
            i=len(cases);cases.append(dict(case_id=i,encoder=name,arm=arm,plaintext_words=words[:count],observed_occurrences=raw,unit_inventory=list(range(8)),atom_alphabet=['0','1'],max_codeword_length=7))
            truth.append(dict(case_id=i,actual_key=bindings,codewords=list(key.values()),actual_source_candidates_by_raw={r:[w for w in words[:3] if ''.join(key[u] for u in w)==r] for r in sorted(set(raw))}))
    return dict(solver_inputs=cases,audit_truth=truth,selection=[dict(source_occurrence_index=row['index'],literal_word=row['literal_word'],units=row['units']) for row in selected],unit_labels=labels,unit_words=words,no_reselection_or_normalization=True,source_training_exposed=True)
