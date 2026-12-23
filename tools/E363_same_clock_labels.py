import copy
def select(pairs,page='f71r',clock='!10:00'):
    found=[]
    for p in pairs:
        if p['page']==page and clock in p['ZL_readiness']['clock_like_comments']:found.append(copy.deepcopy(p))
    if len({p['locus_id'] for p in found})!=len(found):raise ValueError('duplicate original locus refused')
    return sorted(found,key=lambda p:int(p['locus_id'].rsplit('.',1)[1]))
def next_extra(found,old='f71r.2'):
    good=[p for p in found if p['locus_id']!=old and p['both_plain'] and p['plain_equal']]
    return good[0] if good else None
