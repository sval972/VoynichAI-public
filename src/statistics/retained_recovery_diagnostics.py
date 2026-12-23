"""Truth-side diagnostic facts; never an inference or key-selection function."""
def classify_retained(relations,teacher_matches,possible_best_indices):
    allowed={'GT','LT','EQ','UNRESOLVED_OVERLAP'}
    if not isinstance(relations,list) or not relations or len(relations)!=len(teacher_matches) or any(r not in allowed for r in relations) or any(type(b) is not bool for b in teacher_matches):raise ValueError('Explicit nonempty relations/matching truth flags required')
    if not isinstance(possible_best_indices,list) or not possible_best_indices or len(set(possible_best_indices))!=len(possible_best_indices) or any(type(i) is not int or not 0<=i<len(relations) for i in possible_best_indices):raise ValueError('Nonempty valid possible-best indices required')
    if any(same and relation in ['GT','LT'] for same,relation in zip(teacher_matches,relations,strict=True)):raise ValueError('Identical teacher text cannot score strictly differently')
    better=[i for i,r in enumerate(relations) if r=='GT' and not teacher_matches[i]];alltrue=all(teacher_matches[i] for i in possible_best_indices);allbelow=all(r=='LT' for r in relations)
    if better:category='PRIOR_MISSELECTS_WITNESS'
    elif alltrue:category='TRUE_BEST_RETAINED'
    elif allbelow:category='SEARCH_INSUFFICIENT_RETAINED'
    else:category='UNRESOLVED_MODEL_ORDER'
    return dict(diagnostic_category=category,teacher_found_among_retained=any(teacher_matches),possible_best_retained_all_true=alltrue,better_wrong_candidate_indices=better,all_retained_proved_below_teacher=allbelow,no_global_optimum_or_uniqueness_claim=True)
