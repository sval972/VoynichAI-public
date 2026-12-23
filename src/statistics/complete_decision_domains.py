"""Domains from one qualified exact backend; not an independence assertion."""
def summarize(statuses):
    if any(s not in ['POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED',None] for s in statuses):raise ValueError('Recognized statuses required')
    possible=[i for i,s in enumerate(statuses) if s=='POSSIBLE'];impossible=[i for i,s in enumerate(statuses) if s=='IMPOSSIBLE'];unresolved=[i for i,s in enumerate(statuses) if s in ['UNKNOWN_CENSORED',None]]
    if len(possible)>=2:status='MULTIPLE_PROVED_POSSIBLE'
    elif unresolved:status='UNRESOLVED'
    elif len(possible)==1:status='UNIQUE_IN_COMPLETE_DECISION_SET'
    else:status='EMPTY_IN_COMPLETE_DECISION_SET'
    return dict(status=status,possible_indices=possible,impossible_indices=impossible,unresolved_indices=unresolved,complete=not unresolved,independent_second_backend_not_implied=True)
