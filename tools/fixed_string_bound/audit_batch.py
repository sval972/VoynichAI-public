"""Independent in-memory audit on the same single reading. No file or corpus access."""
from functools import lru_cache
from checker import rational, verify


def audit(lines, stream):
    # lines are prevalidated, independently grouped as (sheet, ordered tuple of words).
    words = [w for _,row in lines for w in row]
    n = len(set(''.join(words)))
    assert n and words
    getrank = lru_cache(maxsize=96)(rational)
    reduced = {'sheet':{},'word':{}}
    frequencies = {}
    for w in words:
        frequencies[w]=frequencies.get(w,0)+1
    certificates=set()
    expected_sheets = {h for h,_ in lines}
    proven=set()
    base = None
    count = 0
    def cell(r):
        a = [r['n'],r['rank'],r['lower'],r['upper'],r['state'],n-r['n']]
        for k in [20,22,24,n-1]:
            if not r['n']:
                a.append('vacuous')
            elif k<r['lower']:
                a.append('excluded')
            elif k>=r['upper']:
                a.append('covered')
            else:
                a.append('unresolved')
        return tuple(a)
    def add(kind,rec,num):
        h = reduced[kind]
        k = cell(rec)
        h[k]=h.get(k,0)+num
    stream = iter(stream)
    for tag,z in stream:
        if tag=='summary':
            summary = z
            break
        assert tag not in certificates
        certificates.add(tag)
        if tag=='full':
            assert count==0
            sample=words
            base=z
        elif tag[0]=='block':
            omitted=set(tag[1])
            assert base and len(omitted)==len(tag[1])>0
            assert not (omitted & proven) and all(frequencies[w]==1 for w in omitted)
            sample=[w for w in words if w not in omitted]
            assert z['n']==n and z['rank']==base['rank']
            assert z['lower']==base['upper']==base['lower']
            if base['state']=='literal':
                assert z['state']=='literal'
            else:
                assert base['state']=='compound'
                # Verify that at least one nonliteral is used even on the intersection.
                byword=dict(zip(sorted(set(words)),base['witness'][1],strict=True))
                assert any(len(piece)>1 for w in sample for piece in byword[w])
            proven.update(omitted)
            add('word',base,len(omitted))
        elif tag[0]=='sheet':
            assert tag[1] in expected_sheets
            sample=[w for h,row in lines if h!=tag[1] for w in row]
            add('sheet',z,1)
        else:
            assert tag[0]=='word' and frequencies[tag[1]]==1
            assert tag[1] not in proven
            proven.add(tag[1])
            sample=[w for w in words if w!=tag[1]]
            add('word',z,1)
        verify(sample,n,z,getrank)
        count+=1
    else:
        raise ValueError('summary absent')
    end=object()
    assert next(stream,end) is end and base is not None
    assert {key for kind,key in certificates-{'full'} if kind=='sheet'}==expected_sheets
    assert proven=={w for w in frequencies if frequencies[w]==1}
    for w,v in frequencies.items():
        if v>1:
            add('word',base,v)
    p=base['proof']
    reasons=[v['reason'] or 'open' for v in p.values()]
    checked=dict(full=list(cell(base)),words=len(words),
                 forced={reason:reasons.count(reason) for reason in set(reasons)},
                 saturated=sum(v['r0']==n-1 for v in p.values()),
                 all_saturated=all(v['r0']==n-1 for v in p.values()))
    for kind,length in [('word',len(words)),('sheet',len(expected_sheets))]:
        dist=reduced[kind]
        assert sum(dist.values())==length
        checked[kind]=[list(k)+[v] for k,v in sorted(dist.items())]
    assert checked==summary
    getrank.cache_clear()
    return checked
