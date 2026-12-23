"""Source-independent channel interfaces. The binding supplies only the ordered eligible roster."""
from collections import Counter
import blue_measure as m

def document(views,faces,meta,expected,records):
    assert len(set(faces))==len(faces)==len(meta)*2
    table={(w,p):{} for p in faces for w in views}
    for w,p,mask,tokens in records:
        number,reason,n,ids,d=mask
        assert number not in table[w,p] and len(ids)==len(tokens)
        assert reason in ('strict','uncertain') or not ids
        table[w,p][number]=(mask,list(zip(ids,tokens)))
    result={}
    for w in views:
        def rows(p):
            items=table[w,p]
            assert sorted(v[0] for v in items.values())==sorted(expected[p][w])
            return [(mask[2],values,mask[4]) for _,(mask,values) in sorted(items.items())]
        result[w]=[m.leaf(a,rows(p),rows(q)) for a,p,q in zip(meta,faces[::2],faces[1::2],strict=True)]
    return result

def coverage(rows):
    output={}
    for label,fn in [('exact',lambda x:x),('shape',m.model.shape)]:
        c=Counter()
        for r in rows:
            far={fn(x) for t in rows if t['quire']!=r['quire'] for side in t['sides'] for x in side}
            train=far|{fn(x) for t in rows if t['sheet']!=r['sheet'] for side in t['sides'] for x in side}
            for side in r['sides']:
                words=list(map(fn,side))
                c['tokens']+=len(words)
                c['sides']+=1
                for k,keys in [('sheet',train),('quire',far)]:
                    hits=sum(x in keys for x in words)
                    c[k]+=hits
                    c[k+'_empty']+=int(not hits)
                    c[k+'_unseen']+=len(words)-hits
                    c[k+'_distinct_unknown_per_side']+=len(set(words)-keys)
                c['local_only']+=sum(x in train-far for x in words)
        assert c['local_only']==c['sheet']-c['quire']
        output[label]=dict(c)
    return output

def evaluate(images,rows):
    y=m.contrast(images)
    result={w:m.score(items,y) for w,items in rows.items()}
    return dict(images=images,y=y.tolist(),result=result,joint=all(v['hit'] for v in result.values()))

def check():
    views=['one','two']
    faces=list(range(12))
    meta=[dict(leaf=t,sheet=str(t),quire=str(t//2),hand='x',variety='z',split='group') for t in range(6)]
    mask=[1,'strict',10,list(range(10)),0]
    expected={p:{w:[mask] for w in views} for p in faces}
    rec=[(w,p,mask,['xyz']*5+['abcde'[p//4]*3]*4+['a'+chr(98+p)+'a']) for w in views for p in faces]
    rows=document(views,faces,meta,expected,rec)
    c=coverage(rows['one'])
    assert c['exact']['local_only']==48 and c['exact']['sheet_unseen']==12 and c['shape']['sheet_unseen']==0
    for bad in [rec[1:],rec+rec[:1]]:
        try:document(views,faces,meta,expected,bad)
        except AssertionError:continue
        raise AssertionError
    assert not evaluate([[1,16]]*12,rows)['joint']
