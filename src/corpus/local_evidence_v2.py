"""Corrected E669v2 witness-specific provenance descriptors; original corpus remains authoritative."""
def describe_local(row,ledger,old_strict_eligible):
    if row['split']!='train':raise ValueError('Protected source')
    global_blocks=[]
    if row.get('source_id') not in {'ZL','IT'} or row['alphabet']!={'ZL':'Eva-','IT':'EvaT'}.get(row.get('source_id')):global_blocks.append('SOURCE_ALPHABET_MISMATCH')
    if row['locus_type'] not in ('P0','P1'):global_blocks.append('NON_P0P1')
    if row['invalid_locus']:global_blocks.append('INVALID_LOCUS')
    for flag in ('linked_fragment','truncated','drawing_interruption'):
        if flag in row['line_analysis_exclusions'] or flag in row['flags']:global_blocks.append(flag)
    out=[]
    for i,s in enumerate(ledger['segments']):
        core=s['is_plain_EVA'] and s['verbatim_between_boundaries']
        dot=core and s['explicit_source_period_bounded'];edge=core and s['source_period_or_edge_bounded']
        out.append(dict(segment_index=i,RAW_DOT_INTERIOR=bool(dot),CONSERVATIVE_P0P1_LOCAL=bool(dot and not global_blocks),CONSERVATIVE_P0P1_EDGE_SENSITIVITY=bool(edge and not global_blocks),OLD_STRICT_INTERIOR=bool(old_strict_eligible and 0<i<len(ledger['segments'])-1)))
    return dict(global_blocks=global_blocks,old_strict_eligible=old_strict_eligible,segments=out)
