"""Compare complete archived literal lines without alignment or witness merging."""
def line_index(references):
    lines={}
    for r in references:
        x=r['input_row'];key=(x['folio_group'],x['page'],x['locus_id'])
        if not isinstance(x['token'],str) or x['length']!=len(x['token']) or not x['token']:raise ValueError('literal token')
        if not x['locus_id'].startswith(x['page']+'.'):raise ValueError('locus/page')
        a=lines.setdefault(key,[])
        if type(x['token_index']) is not int or x['token_index']!=len(a):raise ValueError('noncontiguous line')
        if a and x['fold']!=a[0]['input_row']['fold']:raise ValueError('fold mismatch')
        a.append(r)
    return lines

def concordance(left,right):
    a,b=line_index(left),line_index(right);out=[]
    for key in sorted(set(a)|set(b)):
        l,r=a.get(key,[]),b.get(key,[])
        if l and r:
            if l[0]['input_row']['fold']!=r[0]['input_row']['fold']:raise ValueError('cross-witness fold mismatch')
            status='identical' if [x['input_row']['token'] for x in l]==[x['input_row']['token'] for x in r] else 'different'
        else:status='left_only' if l else 'right_only'
        out.append(dict(folio_group=key[0],page=key[1],locus_id=key[2],status=status,left_references=l,right_references=r))
    return out
