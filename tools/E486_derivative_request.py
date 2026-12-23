from fractions import Fraction
def request_for(info,selection):
    if info.get('@id')!=selection['service']['@id'] or selection['image_url']!=info['@id']:raise ValueError('Exact source ID required')
    dims=[info.get('width'),info.get('height')]
    if any(type(v) is not int or v<=0 for v in dims) or dims!=selection['image_dimensions']:raise ValueError('Frozen dimensions mismatch')
    w,h=dims
    if w<4000:raise ValueError('No enlargement')
    ideal=Fraction(4000*h,w);lo=ideal.numerator//ideal.denominator;hi=-(-ideal.numerator//ideal.denominator)
    if not 0<lo<=hi<=4000:raise ValueError('Height limit')
    constraints=[info]+[d for d in info.get('profile',[]) if isinstance(d,dict)]
    for d in constraints:
        for name,need in [('maxWidth',4000),('maxHeight',hi),('maxArea',4000*hi)]:
            if name in d and (type(d[name]) is not int or d[name]<need):raise ValueError('Response limit')
    return dict(url=info['@id']+'/full/4000,/0/default.jpg',source_dimensions=dims,derived_width=4000,allowed_heights=sorted(set([lo,hi])),source_scale_exact={'numerator':4000,'denominator':w},server_resampled=True)
