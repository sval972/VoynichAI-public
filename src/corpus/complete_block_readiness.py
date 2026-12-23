"""Fail-closed source-block eligibility under a separately frozen converter."""
def assess_block(rows,lexer):
    if not rows:raise ValueError('Empty source block')
    rows=sorted(rows,key=lambda r:r['surface_index']);first=rows[0]
    if any(r['role']!='PRIOR_TRAIN' for r in rows):raise ValueError('Protected role')
    if [r['surface_index'] for r in rows]!=list(range(len(rows))):raise ValueError('Broken source order')
    if len({r['pair_id'] for r in rows})!=len(rows):raise ValueError('Duplicate pair ID')
    if any(any(r[k]!=first[k] for k in ('case','block_ordinal','source_path','source_sha256','group_id')) for r in rows):raise ValueError('Mixed source metadata')
    out=dict(case=first['case'],block_ordinal=first['block_ordinal'],source_path=first['source_path'],source_sha256=first['source_sha256'],group_id=first['group_id'],role='PRIOR_TRAIN',pair_ids=[r['pair_id'] for r in rows],parent_tokens=len(rows),supplied_oracle_inputs=True)
    bad=[r['pair_id'] for r in rows if r['status']!='COMPLETE_UNFLAGGED']
    if bad:return dict(**out,disposition='NOT_ALL_COMPLETE_UNFLAGGED',failed_pair_ids=bad)
    bad=[r['pair_id'] for r in rows if r['source_layer_agreement']!='EXACT_SOURCE_LAYER_AGREEMENT']
    if bad:return dict(**out,disposition='SOURCE_LAYER_MISMATCH',failed_pair_ids=bad)
    bad=[r['pair_id'] for r in rows if not r['child_unsandhied_values'] or any(not isinstance(s,str) or not s for s in r['child_unsandhied_values']) or not isinstance(r['parent_FORM'],str) or not r['parent_FORM']]
    if bad:return dict(**out,disposition='EMPTY_ORACLE_COMPONENT',failed_pair_ids=bad)
    inputs=[dict(pair_id=r['pair_id'],child_analysis_ids=r['child_analysis_ids'],child_source_line_ordinals=r['child_source_line_ordinals'],conversion=lexer.convert_components(r['child_unsandhied_values'])) for r in rows]
    bad=[r['pair_id'] for r in inputs if r['conversion']['status']!='EXACT_LITERAL_CONVERSION']
    if bad:return dict(**out,disposition='NOT_CONVERTIBLE_INPUT',failed_pair_ids=bad,input_conversions=inputs)
    targets=[dict(pair_id=r['pair_id'],parent_source_line_ordinal=r['parent_source_line_ordinal'],conversion=lexer.convert_word(r['parent_FORM'])) for r in rows]
    bad=[r['pair_id'] for r in targets if r['conversion']['status']!='EXACT_LITERAL_CONVERSION']
    if bad:return dict(**out,disposition='NOT_CONVERTIBLE_TARGET',failed_pair_ids=bad,input_conversions=inputs,target_conversions=targets)
    words=[p['units'] for r in inputs for p in r['conversion']['parts']];parents=[r['conversion']['units'] for r in targets]
    source=[u for w in words for u in w];target=[u for w in parents for u in w]
    return dict(**out,disposition='READY_IDENTITY' if source==target else 'READY_CHANGED',failed_pair_ids=[],input_conversions=inputs,target_conversions=targets,input_word_units=words,target_parent_units=parents,concatenated_input_units=source,concatenated_target_units=target)
