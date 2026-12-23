"""Preserve original occurrence equations; keep prior answers out of solver data."""
def package_queries(spec,readings,prior_base_status,old_sequence=None):
    words=sorted(set(map(tuple,spec['plaintext_words'])));types=sorted(set(spec['observed_occurrences']));queries=[];references=[]
    def add(kind,constraints,status,indices=None):
        i=len(queries);queries.append(dict(query_id=i,kind=kind,constraints=[[list(w),raw] for w,raw in constraints]));references.append(dict(query_id=i,prior_status=status,original_indices=indices))
    add('BASE',[],prior_base_status)
    for row in readings['marginals']:
        wi,ri=row['word_index'],row['raw_type_index']
        if not 0<=wi<len(words) or not 0<=ri<len(types):raise ValueError('Original marginal index mismatch')
        add('MARGINAL',[(words[wi],types[ri])],row['result']['status'],[ri,wi])
    for row in readings['joint_vectors']:
        indices=row['word_indices']
        if len(indices)!=len(spec['observed_occurrences']) or any(not 0<=wi<len(words) for wi in indices):raise ValueError('Original occurrence vector mismatch')
        add('JOINT',[(words[wi],raw) for wi,raw in zip(indices,spec['observed_occurrences'])],row['result']['status'],indices)
    old=readings.get('old_sequence_rechecks',[])
    if old and old_sequence is None:raise ValueError('Original old raw occurrence sequence required')
    for row in old:
        indices=row['word_indices']
        if len(indices)!=len(old_sequence) or any(raw not in types for raw in old_sequence):raise ValueError('Old sequence alignment mismatch')
        add('OLD_SEQUENCE',[(words[wi],raw) for wi,raw in zip(indices,old_sequence)],row['result']['status'],indices)
    return dict(queries=queries,audit_references=references)
