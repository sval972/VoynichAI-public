"""Describe two existing certificates; never search or infer a preferred key."""
def alignment(cipher,alphabet,key,witness):
    if len(key)!=max(cipher)+1 or len(set(key))!=len(key) or any(type(v) is not int or not 0<=v<len(alphabet) for v in key):raise ValueError('Full injective visible map required')
    fields=('words','rule_ids','emissions','cipher_spans')
    if len({len(witness[k]) for k in fields})!=1:raise ValueError('Parallel witness fields')
    pos=0;steps=[];cover=[]
    for j,(word,rid,piece,span) in enumerate(zip(*(witness[k] for k in fields))):
        if span!=[pos,pos+len(piece)]:raise ValueError('Contiguous emission spans required')
        steps.append(dict(step=j,word=word,rule_id=rid,emission=piece,span=span,source_word_units=len(word),emitted_units=len(piece),identity_rule=rid=='ID',zero_emission=not piece))
        cover.extend(dict(step=j,offset=k) for k in range(len(piece)));pos+=len(piece)
    decoded=''.join(alphabet[key[c]] for c in cipher)
    if pos!=len(cipher) or ''.join(s['emission'] for s in steps)!=witness['output'] or decoded!=witness['output']:raise ValueError('Complete key/output equality required')
    boundaries=sorted({s['span'][1] for s in steps if s['emitted_units'] and 0<s['span'][1]<len(cipher)})
    summary=dict(steps=len(steps),ID_steps=sum(s['identity_rule'] for s in steps),nonID_steps=sum(not s['identity_rule'] for s in steps),zero_emission_steps=sum(s['zero_emission'] for s in steps),positive_emission_steps=sum(not s['zero_emission'] for s in steps),source_word_units=sum(s['source_word_units'] for s in steps),emitted_units=pos,unique_internal_emission_ends=len(boundaries))
    return dict(steps=steps,positions=cover,boundaries=boundaries,summary=summary)

def agreement_runs(flags):
    out=[];start=None
    for j,flag in enumerate(list(flags)+[False]):
        if flag and start is None:start=j
        if not flag and start is not None:out.append([start,j]);start=None
    return out

def describe(cipher,alphabet,reference,candidate,profiles):
    if len(profiles)!=len(alphabet) or any(r['unit_id']!=j or r['unit']!=alphabet[j] for j,r in enumerate(profiles)):raise ValueError('Matching unit-profile frame required')
    left=alignment(cipher,alphabet,reference['mapping'],reference['witness']);right=alignment(cipher,alphabet,candidate['mapping'],candidate['witness']);labels=[];positions=[]
    for c in range(max(cipher)+1):
        a=reference['mapping'][c];b=candidate['mapping'][c];where=[j for j,v in enumerate(cipher) if v==c];labels.append(dict(label=c,reference_unit_id=a,candidate_unit_id=b,positions=where,occurrences=len(where),same=a==b,global_profile_equal=profiles[a]['profile']==profiles[b]['profile']))
    for j,c in enumerate(cipher):positions.append(dict(position=j,label=c,reference_unit_id=reference['mapping'][c],candidate_unit_id=candidate['mapping'][c],same=reference['mapping'][c]==candidate['mapping'][c],reference=left['positions'][j],candidate=right['positions'][j]))
    changed=sum(not r['same'] for r in labels);different=sum(not r['same'] for r in positions);shared=sorted(set(left['boundaries'])&set(right['boundaries']));union=sorted(set(left['boundaries'])|set(right['boundaries']));profile_conflicts=sum(not r['global_profile_equal'] for r in labels if not r['same'])
    summary=dict(visible_labels=len(labels),positions=len(cipher),differing_labels=changed,agreeing_labels=len(labels)-changed,differing_positions=different,agreeing_positions=len(cipher)-different,profile_conflicts_on_differing_labels=profile_conflicts,reference_path=left['summary'],candidate_path=right['summary'],shared_internal_emission_ends=len(shared),union_internal_emission_ends=len(union),P1=2*changed>len(labels) and 2*different>len(cipher),P2=changed>0 and profile_conflicts==changed,not_all_keys_or_paths=True,no_causal_solver_preference_claim=True)
    return dict(summary=summary,labels=labels,positions=positions,agreement_runs=agreement_runs([r['same'] for r in positions]),reference=left,candidate=right,shared_boundaries=shared,union_boundaries=union)
