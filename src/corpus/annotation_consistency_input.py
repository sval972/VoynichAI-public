"""New annotation-consistency projection; never reclassifies E731's gate."""
COMPLETE={'COMPLETE_UNFLAGGED','COMPLETE_RECONSTRUCTION_KEY_PRESENT'}

def prepare_block(rows,lexer,old):
    if not rows:raise ValueError('Empty block')
    pp=sorted(rows,key=lambda r:r['surface_index']);f=pp[0]
    if any(r['role']!='PRIOR_TRAIN' for r in pp):raise ValueError('Protected role')
    if [r['surface_index'] for r in pp]!=list(range(len(pp))) or len({r['pair_id'] for r in pp})!=len(pp):raise ValueError('Broken indices or duplicate IDs')
    if any(any(r[k]!=f[k] for k in ('case','block_ordinal','group_id','source_path','source_sha256')) for r in pp):raise ValueError('Mixed source')
    if any(r['status'] not in COMPLETE|{'INCOMPLETE'} for r in pp):raise ValueError('Unknown provider status')
    if old['pair_ids']!=[r['pair_id'] for r in pp]:raise ValueError('Old population differs')
    incomplete=[r['pair_id'] for r in pp if r['status']=='INCOMPLETE']
    quality='INCOMPLETE' if incomplete else 'COMPLETE_FLAG_PRESENT' if any(r['status']=='COMPLETE_RECONSTRUCTION_KEY_PRESENT' for r in pp) else 'ALL_COMPLETE_UNFLAGGED'
    out=dict(case=f['case'],block_ordinal=f['block_ordinal'],group_id=f['group_id'],source_path=f['source_path'],source_sha256=f['source_sha256'],role='PRIOR_TRAIN',pair_ids=[r['pair_id'] for r in pp],pair_statuses=[r['status'] for r in pp],source_layer_agreements=[r['source_layer_agreement'] for r in pp],source_layer_stratum='EXACT' if all(r['source_layer_agreement']=='EXACT_SOURCE_LAYER_AGREEMENT' for r in pp) else 'MISMATCH',quality_stratum=quality,old_E731_disposition=old['disposition'],parent_tokens=len(pp),source_QA_and_words_are_supplied_oracles=True)
    if incomplete:return dict(**out,disposition='NOT_RUN_INCOMPLETE',failed_pair_ids=incomplete)
    bad=[r['pair_id'] for r in pp if not r['child_unsandhied_values'] or any(not isinstance(s,str) or not s for s in r['child_unsandhied_values']) or not isinstance(r['parent_FORM'],str) or not r['parent_FORM']]
    if bad:return dict(**out,disposition='NOT_RUN_EMPTY',failed_pair_ids=bad)
    inputs=[dict(pair_id=r['pair_id'],child_analysis_ids=r['child_analysis_ids'],child_source_line_ordinals=r['child_source_line_ordinals'],conversion=lexer.convert_components(r['child_unsandhied_values'])) for r in pp]
    bad=[r['pair_id'] for r in inputs if r['conversion']['units'] is None]
    if bad:return dict(**out,disposition='NOT_RUN_INPUT_CONVERSION',failed_pair_ids=bad,input_conversions=inputs)
    targets=[dict(pair_id=r['pair_id'],parent_source_line_ordinal=r['parent_source_line_ordinal'],conversion=lexer.convert_word(r['parent_FORM'])) for r in pp]
    bad=[r['pair_id'] for r in targets if r['conversion']['units'] is None]
    if bad:return dict(**out,disposition='NOT_RUN_TARGET_CONVERSION',failed_pair_ids=bad,input_conversions=inputs,target_conversions=targets)
    words=[''.join(p['units']) for r in inputs for p in r['conversion']['parts']];parents=[''.join(r['conversion']['units']) for r in targets]
    return dict(**out,disposition='READY',failed_pair_ids=[],input_conversions=inputs,target_conversions=targets,words=words,target_parents=parents,target=''.join(parents),identity=''.join(words)==''.join(parents))
