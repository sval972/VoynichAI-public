"""Anonymized diplomatic retrieval on Danielsen's independently located chapter pair."""
from collections import Counter,defaultdict
from hashlib import sha256
import json,re,sys
from itertools import groupby
from pathlib import Path
import xml.etree.ElementTree as ET

CACHE=Path('cache/dec04-source')
def records():
    raw=json.loads((CACHE/'runicus.xml').read_text(encoding='utf8'))['data']
    # The diplomatic layer uses literal Unicode. Unresolved entities are
    # never read as letters. The facsimile and apparatus are not token inputs.
    assert not re.search(r'&[\w.:-]+;', ''.join(re.findall(r'<me:dipl>(.*?)</me:dipl>',raw,re.S)))
    raw=re.sub(r'<!DOCTYPE.*?\]>', '',raw,count=1,flags=re.S)
    raw=re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;)[\w.:-]+;','\ufffd',raw)
    body=ET.fromstring(raw).find('.//{*}body')
    page=None;line=0;out=[]
    def tag(e):return e.tag.rsplit('}',1)[-1]
    def walk(e,ch):
        nonlocal page,line
        t=tag(e)
        if t in ('note','facs','fw','head'):return
        if t=='div' and e.get('type')=='chapter':ch=e.get('n','?')
        if t=='pb':page=e.get('n');line=1
        if t=='lb':line=int(e.get('n','0'))
        if t=='w':
            d=e.find('.//{*}dipl')
            pieces=defaultdict(list)
            def read(q):
                nonlocal page,line
                name=tag(q)
                if name in ('pb','lb'):walk(q,ch);return
                if name in ('del','note'):return
                if q.text:pieces[page,line].append(q.text)
                for child in q:
                    read(child)
                    if child.tail:pieces[page,line].append(child.tail)
            if d is not None:read(d)
            fragments={k:re.sub(r'\s+','',''.join(v)).lower() for k,v in pieces.items()}
            fragments={k:v for k,v in fragments.items() if v}
            word=''.join(fragments.values())
            valid=bool(word and word.isalpha() and d is not None and not any(tag(q) in ('unclear','gap','supplied','add','del','abbr') for q in d.iter()))
            if page and int(re.match(r'\d+',page)[0])<=82:
                out.append((ch,word if valid else None,fragments))
            return
        for child in e:walk(child,ch)
    walk(body,None)
    return out

def call(query,offers):
    mask=query.index(None);scores=[]
    for handle,row in offers:
        assert len(row)==len(query) and all(x is not None for x in row)
        scores.append((sum(x==y for x,y in zip(query,row) if x is not None),handle,row[mask]))
    if not scores:return (),0,False
    high=max(x[0] for x in scores);best=[x for x in scores if x[0]==high]
    return best,high,len(best)==1 and 5*high>=4*(len(query)-1)

def main(secondary=False):
    rows=records();words=[r[1] for r in rows];chapter=[r[0] for r in rows]
    a=[i for i,(ch,_,f) in enumerate(rows) if ch=='66' and f and next(iter(f))[0] in ('19r','19v')]
    b=[i for i,(ch,_,f) in enumerate(rows) if ch=='67' and f and next(iter(f))[0] in ('19v','20r')]
    assert a==list(range(min(a),max(a)+1)) and b==list(range(min(b),max(b)+1))
    assert next(iter(rows[a[0]][2]))==('19r',13) and next(iter(rows[b[0]][2]))==('19v',9)
    assert next(iter(rows[b[-1]][2]))==('20r',5)
    # The anecdote is already exposed. Use only its location for exclusion.
    exclusions={loc for i in a+b if re.search('æm[uv]æ[lt]', ''.join(rows[i][2].values())) for loc in rows[i][2]}
    assert exclusions
    eligible=[i for i in b[1:-1] if words[i] and len(rows[i][2])==1 and not exclusions.intersection(rows[i][2])]
    center=eligible[(len(eligible)-1)//2]
    if secondary:
        runs=[list(g) for ok,g in groupby(b,key=lambda i:bool(words[i]) and not exclusions.intersection(rows[i][2])) if ok]
        run=max((r for r in runs if set(r)&set(eligible)),key=len)
        seats=[i for i in run if i in eligible]
        center=seats[(len(seats)-1)//2]
    true=words[center]; n=len(words); ar=set(a);br=set(b)
    def opaque(w):return sha256(('scanian-v1/'+w).encode()).digest()[:16]
    def assess(window,items):
        offers=[];key={}; wrongch=set();same=0
        for inds,vs in items:
            if any(j in br for j in inds) or any(v is None for v in vs):continue
            positive=all(j in ar for j in inds)
            if not positive and any(j in ar for j in inds):continue
            h=sha256(repr(inds).encode()).hexdigest(); key[h]=(positive,inds)
            offers.append((h,tuple(map(opaque,vs))))
            if not positive:
                wrongch.add(chapter[inds[0]])
                same+=sum(x==y for x,y in zip(window,vs) if x is not None)>=2
        result=dict(offers=len(offers),positive=sum(p for p,_ in key.values()),wrong_chapters=len(wrongch),two_or_more_shared_visible_positions=same)
        for arm in ('present','absent'):
            panel=[(h,v) for h,v in offers if arm=='present' or not key[h][0]]
            best,score,accepted=call([opaque(w) if w else None for w in window],panel)
            candidate=best[0] if accepted else None
            result[arm]=dict(best_score=score,ties=len(best),distinct_top_words=len({r[2] for r in best}),
                released=accepted,copy_located=bool(candidate and key[candidate[1]][0]),
                word_correct=bool(candidate and candidate[2]==opaque(true)),word=next((words[j] for j in key[candidate[1]][1] if words[j] and opaque(words[j])==candidate[2]),None) if candidate else None,
                donor_station=list(rows[key[candidate[1]][1][window.index(None)]][2]) if candidate else None)
        return result
    trials={}
    for k in range(3,22,2):
        lo=center-k//2;hi=lo+k
        if lo<b[0] or hi-1>b[-1] or None in words[lo:hi]:
            trials[k]={'unassessable':True};continue
        window=words[lo:hi];window[k//2]=None
        trials[k]=assess(window,((range(i,i+k),words[i:i+k]) for i in range(n-k+1)))
    lines=defaultdict(list)
    for i,(_,word,fragments) in enumerate(rows):
        for loc,part in fragments.items():lines[loc].append((i,part if word else None))
    at=next(iter(rows[center][2]));q=lines[at]
    window=[None if i==center else w for i,w in q]
    baseline=assess(window,(([i for i,_ in v],[w for _,w in v]) for v in lines.values() if len(v)==len(q))) if window.count(None)==1 else {'unassessable':True}
    result=dict(copies=[len(a),len(b)],anecdote_excluded=sorted(exclusions),eligible_centers=len(eligible),query=at,word=true,
                chapter_tokens_without_certain_form=[sum(not words[i] for i in part) for part in (a,b)],spans=trials,whole_line=baseline)
    name='scanian_copy_secondary' if secondary else 'scanian_copy'
    Path('results/preparation/'+name+'.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(result['copies'],at,true,[(k,v.get('present',{}).get('word_correct'),v.get('absent',{}).get('released')) for k,v in trials.items()],baseline)


if __name__=='__main__':main('secondary' in sys.argv)
