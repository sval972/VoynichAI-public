"""Conservative comparison; a limited/missing method is not confirmation."""
ALLOWED={'POSSIBLE','IMPOSSIBLE','UNKNOWN_CENSORED',None}
COMPLETE={'POSSIBLE','IMPOSSIBLE'}
def compare(left,right):
    if left not in ALLOWED or right not in ALLOWED:raise ValueError('Recognized exact decision statuses required')
    if left in COMPLETE and right in COMPLETE:
        if left!=right:raise ValueError('Complete independent decisions disagree')
        return dict(status=left,independently_confirmed=True,single_method_decision=None)
    single=left if left in COMPLETE else (right if right in COMPLETE else None)
    return dict(status='UNRESOLVED',independently_confirmed=False,single_method_decision=single,missing_methods=int(left is None)+int(right is None),censored_methods=int(left=='UNKNOWN_CENSORED')+int(right=='UNKNOWN_CENSORED'))

def domain_summary(consensus_rows):
    positive=[i for i,r in enumerate(consensus_rows) if r['status']=='POSSIBLE'];negative=[i for i,r in enumerate(consensus_rows) if r['status']=='IMPOSSIBLE'];unresolved=[i for i,r in enumerate(consensus_rows) if r['status']=='UNRESOLVED']
    if len(positive)>=2:status='MULTIPLE_CONFIRMED'
    elif unresolved:status='UNRESOLVED'
    elif len(positive)==1:status='SINGLETON_CONFIRMED'
    else:status='EMPTY_CONFIRMED'
    return dict(status=status,confirmed_possible_indices=positive,confirmed_impossible_indices=negative,unresolved_indices=unresolved,domain_complete=not unresolved)
