def inventory(rows,targets):
    index={}
    for r in rows:
        if r['split']!='train':raise ValueError('Protected input')
        key=(r['source_id'],r['page'],r['locus_number'])
        if key in index:raise ValueError('Duplicate source locus')
        index[key]=r
    out=[]
    for number in sorted(targets):
        for s in ('ZL','IT'):
            target=index.get((s,'f76r',number))
            if target is None:raise ValueError('Frozen target absent')
            before=index.get((s,'f76r',number-1));after=index.get((s,'f76r',number+1))
            if target['locus_type']!='L0' or target['locator']!='*' or target['text_without_comments']!='s':raise ValueError('Frozen target mismatch')
            out.append(dict(source_id=s,locus_number=number,previous=before,target=target,following=after,following_same_line_paragraph=None if after is None else after['locator']=='=' and after['locus_type'] in ('P0','P1'),following_paragraph_start=None if after is None else after['paragraph_start']))
    return out

def predictions(records):
    def grade(key):
        values=[r[key] for r in records]
        return 'UNKNOWN' if any(v is None for v in values) else 'PASS' if all(values) else 'FAIL'
    return dict(S1='PENDING_INDEPENDENT',S2=grade('following_same_line_paragraph'),S3=grade('following_paragraph_start'))
