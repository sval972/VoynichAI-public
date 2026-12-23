"""Independent joint-rule verifier; never imports the producer."""
def verify(rows,result):
    if [r['role']for r in rows]!=['ENGLISH','CHARACTERY']:raise ValueError('Role order')
    hashes=[];complete=[];expected=[]
    for row in rows:
        m=row['acquisition'];d=row['audit'];e=m['entity']
        if d['P0']!='PASS_SCOPED_PROVENANCE'or not d['all_owned_children_ended']or not d['source_identity_after']:raise ValueError('Process provenance')
        hashes.append(e['sha256']if e is not None else None)
        complete.append(m['body_status']=='COMPLETE'and d['primary']is True and d['complete_common_contracts_identical']is True)
        expected.append({'role':row['role'],'body_status':m['body_status'],'decoder_status':d['status'],'primary':d['primary'],'complete_common_contracts_identical':d['complete_common_contracts_identical'],'common':d['common'],'source_bytes':e['retained_bytes']if e is not None else None,'source_SHA256':e['sha256']if e is not None else None})
    distinct=None if None in hashes else len(set(hashes))==2
    answer=True if complete==[True,True]and distinct is True else None
    state='FIXED_PAIR_TECHNICAL_UNASSESSED'
    if complete==[True,True]:state='FIXED_PAIR_TWO_DECODER_CONTRACTS_PASS'if distinct else'SAME_BYTES_AT_FIXED_PAIR_ADDRESSES'
    assert result==dict(P0='PASS_SCOPED_PROVENANCE',status=state,primary=answer,target_summaries=expected,distinct_retained_source_bytes=distinct)
    return True
