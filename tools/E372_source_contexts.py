def project(rows, node):
    by={}; neighbours={}
    for r in rows:
        if r['split']!='train':raise ValueError('Protected input')
        key=(r['source_id'],r['locus_id'])
        nk=(r['source_id'],r['page'],r['locus_number'])
        if key in by or nk in neighbours:raise ValueError('Duplicate source identity')
        by[key]=r;neighbours[nk]=r
    out=[]
    for e in node['incidence']:
        witnesses={}
        for s in ('ZL','IT'):
            r=by.get((s,e['locus_id']))
            if r is None:raise ValueError('Missing witness')
            i=e['token_index']
            if i<0 or i>=len(r['segments']) or r['segments'][i]!=node['token']:raise ValueError('Target position mismatch')
            if any(r[k]!=e[j] for k,j in [('page','page'),('locus_type','locus_type'),('locator','locator'),('folio_group','physical_group')]):raise ValueError('Incidence metadata mismatch')
            witnesses[s]=r
        context={}
        if e['role']=='ILLUSTRATION':
            for s,r in witnesses.items():
                context[s]={name:neighbours.get((s,r['page'],r['locus_number']+offset)) for name,offset in [('previous',-1),('following',1)]}
        out.append(dict(incidence=e,original_witness_rows=witnesses,numeric_source_neighbours=context,numeric_adjacency_not_linguistic_join=True))
    return out
