"""Registered joint technical outcome; no winning-subset projection."""
ROLES=['ENGLISH','CHARACTERY']
def decide(rows):
    assert type(rows)is list and len(rows)==2 and [v['role']for v in rows]==ROLES
    summaries=[];hashes=[];ready=True
    for row in rows:
        acq=row['acquisition'];audit=row['audit'];entity=acq['entity']
        assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['all_owned_children_ended']and audit['source_identity_after']
        ready=ready and acq['body_status']=='COMPLETE'and audit['primary']is True and audit['complete_common_contracts_identical']is True
        hashes.append(None if entity is None else entity['sha256'])
        summaries.append(dict(role=row['role'],body_status=acq['body_status'],decoder_status=audit['status'],primary=audit['primary'],complete_common_contracts_identical=audit['complete_common_contracts_identical'],common=audit['common'],source_bytes=None if entity is None else entity['retained_bytes'],source_SHA256=None if entity is None else entity['sha256']))
    distinct=None if any(h is None for h in hashes)else hashes[0]!=hashes[1]
    if ready and distinct is True:status='FIXED_PAIR_TWO_DECODER_CONTRACTS_PASS';primary=True
    elif ready and distinct is False:status='SAME_BYTES_AT_FIXED_PAIR_ADDRESSES';primary=None
    else:status='FIXED_PAIR_TECHNICAL_UNASSESSED';primary=None
    return dict(P0='PASS_SCOPED_PROVENANCE',status=status,primary=primary,target_summaries=summaries,distinct_retained_source_bytes=distinct)
