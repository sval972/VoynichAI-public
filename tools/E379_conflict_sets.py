"""Certificates on complete finite subset results; never relabel censored zero."""
def certificates(records, fullmask):
    by={r['mask']:r for r in records}
    if len(by)!=fullmask or set(by)!=set(range(1,fullmask+1)):raise ValueError('Complete mask lattice required')
    zero=lambda r:r['status']=='COMPLETE' and r['count']==0
    positive=lambda r:r['status']=='COMPLETE' and r['count']>0
    minimal=[];maximal=[];uncertain=[]
    for m,r in sorted(by.items()):
        if zero(r):
            below=[s for s in by if s!=m and s&m==s]
            if all(positive(by[s]) for s in below):minimal.append(m)
            elif not any(zero(by[s]) for s in below):uncertain.append(dict(mask=m,kind='minimal_conflict'))
        if positive(r):
            above=[s for s in by if s!=m and s&m==m]
            if all(zero(by[s]) for s in above):maximal.append(m)
            elif not any(positive(by[s]) for s in above):uncertain.append(dict(mask=m,kind='maximal_fit'))
    return dict(minimal_conflicts=minimal,maximal_fits=maximal,uncertain_certificates=uncertain)
