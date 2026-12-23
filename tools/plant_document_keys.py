"""Formal description universe only. All line numbers one-based, no image reads."""
from pathlib import Path
import sys, re, html, collections, json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_plant_trait_documents import text

def books():
    return (text('3003.txt','8d99df9a84e10cbbd34e0a8f89658693d5db57661393ef59b3523d7cac81c643'),
            text('45676-h.htm','43731f9f160481ddcf2bb3964577868d6c0186a358402a42a8905e3f94b9a3ce'))

name=r'([^\W\d_][^\W\d_]+)\s+([^\W\d_]+)(?=[\s,;.)]|$)'
def key(m):
    assert m[1][0].isupper(),m[1]
    return m[1].capitalize()+' '+m[2].lower()

def formal(b):
    for i,s in enumerate(b):
        if not re.match(r'(?i)^flower(?:s|\s*-\s*heads?)?\s+-',s):
            continue
        start=max(0,i-6)
        pre='\n'.join(b[start:i])
        names=list(re.finditer(r'\(\s*'+name,pre))
        j=i+1
        while j<len(b) and b[j].strip():
            j+=1
        field=re.split(r'(?i)\b(?:stems?|leaves|leaf|fruits?|(?:preferred )?habitat|flowering(?: season)?|distribution)\s*[:\-]',
                       ' '.join(b[i:j]))[0].strip()
        m=names[-1] if names else None
        yield (i+1,key(m) if m else None,1+start+pre[:m.start()].count('\n') if m else None,field)

def guide(r):
    page=fig=None
    for i,s in enumerate(r):
        start=re.search(r'id="Page_(\d+)"',s)
        if start:
            page,fig=int(start[1]),None
        pic=re.search(r'<img src="images/p(\d+).jpg"',s)
        if pic:
            fig=int(pic[1])
        if not s.startswith('<p class="genus">'):
            continue
        j=i
        while '</p>' not in r[j]:
            j+=1
        t=html.unescape(' '.join(r[i:j+1]))
        if 'class="sc"' not in t.split('<i>')[0]:
            continue
        lab=re.search(r'^\s*<p class="genus">\s*\(([A-Z])\)',s)
        m=re.search(r'<i>\s*'+name,t.replace('</i>',')'))
        yield (i+1,key(m) if m else None,page if page is not None and page==fig else None,lab[1] if lab else None)

pos={7547,12901,12932,13154,16864}
neg={803,1409,1988,3149,3329,3467,4259,4293,4459,4719,7099,7324,8120,8747,8861,8915,9042,9269,9291,9333,9839,11592,11971,11997,12326,13685,13965,14901,15390,15599,16065,16653,17319,18154,18328,18434,18629,18742}
hedge={4422,6720,8208,11799}
mixed={1740,2556,3361,3624,5433,5784,6011,7182,7789,10124,10540,10659,12028,13512,13563,15490,17251,18215}

# Line-by-line adjudication of description cues. No other entries inferred negative.
remedy={7547:'7590-92',8915:'8953-55',9333:'9358-61',12326:'12344-54',12932:'12958-64',18154:'18206-09'}
def main():
    b,r=books()
    a=list(formal(b))
    g=list(guide(r))
    assert [len(a),len(g)]==[286,338]
    for z,total in [(a,278),(g,319)]:
        assert sum(bool(t[1]) for t in z)==len({t[1] for t in z if t[1]})==total
    assert all(p for j,k,p,t in g)
    assert {i for i,k,_,f in a if k and re.search(r'(?i)solitary|singly',f)}<=neg|hedge|mixed|{3246}
    assert all(re.search(r'(?i)solitary|singly',f) for i,k,_,f in a if i in neg)
    assert all(re.search(r'(?i)heads\b',f) and re.search(r'(?i)terminal|summit',f) and
               re.search(r'(?i)cluster|cym|corymb',f) for i,k,_,f in a if i in pos)
    assert set(remedy)<=neg|pos
    assert len(pos|neg|hedge|mixed)==sum(map(len,(pos,neg,hedge,mixed)))
    links={}
    for i,k,j,f in a:
        if not k:
            continue
        status=('cluster' if i in pos else 'solitary' if i in neg else
                'mixed/unclear' if i in mixed else 'qualified' if i in hedge else 'insufficient')
        v=dict(name_line=j,flower_line=i,description=status,remedy=remedy.get(i))
        for l,n,p,t in g:
            if n==k:
                # Independent page and image containment, no image decoding.
                u=max(e for e in range(l-1) if r[e].startswith('<div class="pb"'))
                assert f'id="Page_{p}"' in r[u]
                assert re.findall(r'images/(p\d+.jpg)',' '.join(r[u:l]))==[f'p{p:03d}.jpg']
                many=sum(x[2]==p for x in g)>1
                v.update(reed_line=l,page=p,panel=t or ('unresolved' if many else 'sole heading'))
        links[k]=v
    matched=[v for v in links.values() if 'page' in v]
    assert len(matched)==120
    direct=[v for v in matched if v['description'] in ['cluster','solitary']]
    certain=[v for v in direct if v['panel']!='unresolved']
    for subset in [matched,direct,certain]:
        print(len(subset),collections.Counter(t['description'] for t in subset),
              'pages',len({t['page'] for t in subset}),'remedy',sum(bool(t['remedy']) for t in subset))
    print('exact permitted',[(k,v['page'],v['panel']) for k,v in links.items()
                             if v in certain and v['page'] in (57,156,177,207)])
    assert len({(x['page'],x['panel']) for x in certain})==len(certain)
    result=dict(entries=links,no_name=[i for i,n,j,f in a if not n],
                guide=[dict(line=i,name=k,page=p,label=t) for i,k,p,t in g])
    out=Path(__file__).resolve().parents[1]/'reports/plant_document_keys.json'
    raw=(json.dumps(result,sort_keys=True,indent=1)+'\n').encode()
    if out.exists():
        assert out.read_bytes()==raw
    else:
        with out.open('xb') as fp:
            fp.write(raw)

if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise SystemExit(2)
    main()
