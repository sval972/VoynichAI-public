from fractions import Fraction

def foreground_index(record):
    w,h=record['band_size'];by={};indices=set()
    for e in record['all_global_components']:
        c=e['component'];ps=c['pixels']
        if len(ps)!=c['area'] or len(set(ps))!=len(ps) or any(type(p) is not int or not 0<=p<w*h for p in ps):raise ValueError('Exact bounded component membership required')
        if not ps or e['component_index'] in indices:raise ValueError('Nonempty uniquely indexed component required')
        indices.add(e['component_index'])
        xs=[p%w for p in ps];ys=[p//w for p in ps]
        if c['bbox']!=[min(xs),min(ys),max(xs)+1,max(ys)+1]:raise ValueError('Exact component bounds required')
        for p in ps:
            if p in by:raise ValueError('Overlapping source components')
            by[p]=dict(component_index=e['component_index'],owner=e['owner'],component_area=c['area'])
    return by

def compare(reference,query,owner):
    if reference['band_size']!=query['band_size']:raise ValueError('Source geometry mismatch')
    refindex=foreground_index(reference);qindex=foreground_index(query)
    def major(record):
        es=[e for e in record['all_global_components'] if e['owner']==owner and e['component']['area']>=12]
        if len(es)!=1:raise ValueError('One fixed supplied major required')
        return es[0]
    a=major(reference);b=major(query);r=set(a['component']['pixels']);q=set(b['component']['pixels']);lost=[]
    for p in sorted(r-q):
        e=qindex.get(p)
        fate='absent' if e is None else 'present_same_owner_other_component' if e['owner']==owner else 'present_unknown_owner' if e['owner'] is None else 'present_other_owner'
        lost.append(dict(pixel=p,fate=fate,query_component=e))
    ra=a['component']['bbox'];qb=b['component']['bbox'];rd=[ra[2]-ra[0],ra[3]-ra[1]];qd=[qb[2]-qb[0],qb[3]-qb[1]]
    change=[Fraction(abs(y-x),x) for x,y in zip(rd,qd)]
    union=r|q;inter=r&q;raw=Fraction(len(inter),len(union))
    return dict(reference_component_index=a['component_index'],query_component_index=b['component_index'],reference_bbox=ra,query_bbox=qb,reference_dimensions=rd,query_dimensions=qd,reference_area=len(r),query_area=len(q),shared_pixels=sorted(inter),query_only_pixels=sorted(q-r),reference_missing_pixel_fates=lost,raw_pixel_jaccard=[raw.numerator,raw.denominator],absolute_relative_dimension_changes=[[v.numerator,v.denominator] for v in change],extent_shift_at_least_one_fifth=any(v>=Fraction(1,5) for v in change),fate_counts={name:sum(e['fate']==name for e in lost) for name in ('absent','present_same_owner_other_component','present_other_owner','present_unknown_owner')},global_reference_foreground=len(refindex),global_query_foreground=len(qindex),global_query_subset_reference=set(qindex)<=set(refindex),global_reference_subset_query=set(refindex)<=set(qindex))
