"""Finite crop geometry and explicit provisional physical outcome rule."""
SLOTS=tuple(f'P{i}{s}' for i in range(1,5) for s in 'ab')
def checked_box(box,size):
    if len(box)!=4 or any(type(v)!=int for v in box):raise ValueError('Four integer pixel bounds')
    x,y,z,t=box
    if not (0<=x<z<=size[0] and 0<=y<t<=size[1] and z-x<=2793 and t-y<=220):raise ValueError('Finite exact source rectangle required')
    return tuple(box)
def outcome(pairs):
    if [r['pair'] for r in pairs]!=[1,2,3,4]:raise ValueError('All four original pairs required')
    for r in pairs:
        allowed=('COMPARABLE','INCOMPATIBLE','UNCLEAR') if r['pair'] in (1,3) else ('DISTINCT','COLLAPSED','UNCLEAR')
        if r['judgment'] not in allowed:raise ValueError('Wrong pair judgment')
        if not all(r['secure_endpoints']) and r['judgment']!='UNCLEAR':raise ValueError('Uncertain endpoint veto')
        if len(r['secure_endpoints'])!=2:raise ValueError('Two endpoints required')
    if any(r['judgment'] in ('INCOMPATIBLE','COLLAPSED') for r in pairs):return 'TARGETED_MISMATCH_PRESENT'
    if all(r['judgment']==('COMPARABLE' if r['pair'] in (1,3) else 'DISTINCT') for r in pairs):return 'LIMITED_GRAPHIC_CORRESPONDENCE'
    return 'UNASSESSABLE_PANEL'
