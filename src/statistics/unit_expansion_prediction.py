"""Separate key ambiguity, reading ambiguity and unseen-unit abstention."""
def predict(units, solutions, search_status, observed_units):
    if search_status not in ['COMPLETE','CENSORED']:
        raise ValueError('Explicit search status required')
    if not units or any(type(u) is not int or u<0 for u in units):
        raise ValueError('Opaque nonnegative integer units required')
    unseen=sorted(set(units)-set(observed_units))
    if unseen:
        return dict(classification='UNSEEN_UNIT_ABSTAIN',unseen_units=unseen,
                    candidate_readings=[],certified_model_unique_reading=False)
    readings=set()
    for solution in solutions:
        key=dict(solution)
        if len(key)!=len(solution) or any(u not in key for u in observed_units):
            raise ValueError('Complete observed-unit key required')
        readings.add(''.join(key[u] for u in units))
    candidates=sorted(readings)
    if not candidates:
        classification='UNKNOWN_NO_RETURNED_KEYS' if search_status=='CENSORED' else 'NO_MODEL_KEYS'
    elif len(candidates)>1:
        classification='AMBIGUOUS_PROVED_BY_CANDIDATES'
    elif search_status=='COMPLETE':
        classification='MODEL_UNIQUE_READING'
    else:
        classification='PARTIAL_LIST_UNANIMITY_UNCERTIFIED'
    return dict(classification=classification,unseen_units=[],
                candidate_readings=candidates,
                certified_model_unique_reading=classification=='MODEL_UNIQUE_READING')
