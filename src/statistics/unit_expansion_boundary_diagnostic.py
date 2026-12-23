def compare(units,truth_key,candidate_key):
    if set(truth_key)!=set(candidate_key) or any(type(u) is not int for u in truth_key):
        raise ValueError('Matching opaque unit domains required')
    if any(type(v) is not str or not v for key in [truth_key,candidate_key] for v in key.values()):
        raise ValueError('Nonempty literal expansions required')
    different=sorted(u for u in truth_key if truth_key[u]!=candidate_key[u])
    missing=sorted(set(units)-set(truth_key));exercised=sorted(set(units)&set(different))
    if missing:
        return dict(classification='UNSEEN_UNIT_ABSTAIN',different_units=different,
          differing_units_in_sequence=exercised,unseen_units=missing,
          true_reading=None,candidate_reading=None,true_boundaries=None,candidate_boundaries=None)
    def expand(key):
        pieces=[key[u] for u in units];boundaries=[0]
        for v in pieces:boundaries.append(boundaries[-1]+len(v))
        return ''.join(pieces),boundaries
    true,tb=expand(truth_key);other,cb=expand(candidate_key)
    if not different:category='IDENTICAL_KEY_VALUES'
    elif not exercised:category='DIFFERENCES_NOT_EXERCISED'
    elif true!=other:category='CHANGED_WORD_READING'
    else:
        assert tb!=cb
        category='BOUNDARY_SHIFT_MASKED_IN_WORD'
    return dict(classification=category,different_units=different,
      differing_units_in_sequence=exercised,unseen_units=[],
      true_reading=true,candidate_reading=other,true_boundaries=tb,candidate_boundaries=cb)
