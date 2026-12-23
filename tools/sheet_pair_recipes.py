"""Public cookbook intake, inert local XHTML and text only. Never retrieves assets."""
import hashlib,re,sys,unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter

BASE=Path(__file__).resolve().parents[1]/'literature/raw/E2412_recipes'


def raw(name,pin):
    b=(BASE/name).read_bytes()
    if hashlib.sha256(b).hexdigest()!=pin:
        raise ValueError('edition')
    return b


def words(t):
    t=unicodedata.normalize('NFKD',t).replace('œ','oe').replace('æ','ae')
    t=''.join(c for c in t if not unicodedata.combining(c))
    return re.findall('[a-zA-Z]+',t)


def recipes(root):
    active=False
    for idx,h in enumerate(root):
        if h.tag=='div':
            for title in h.iter('h2'):
                head=' '.join(''.join(title.itertext()).split())
                if head.startswith('CHAPTER III '):
                    active=True
                if head.startswith('CHAPTER XXXVII '):
                    return
        if not active or h.tag not in ('h3','h4') or idx+2>=len(root):
            continue
        group,p=root[idx+1:idx+3]
        if group.tag!='div' or 'lg-container-b' not in group.get('class','').split():
            continue
        lines=[''.join(d.itertext()).strip() for d in group.iter('div') if d.get('class')=='line']
        if sum(any(c.isnumeric() for c in z) for z in lines)<2:
            continue
        if p.tag!='p' or p.get('class')!='c009':
            continue
        for x in p.iter('span'):
            if x.get('class')=='pageno':
                x.text=''
        yield idx,words(''.join(p.itertext()))
    raise ValueError('end chapter')


def source():
    b=raw('65061-h.htm','dbe92043d7888caf7da1be54bde0ab577bf5db8dcaa6d5c907421f59fb1626ff')
    v=b.decode('utf8')
    body=v[v.index('<body'):v.index('</body>')+7]
    if any(t in body.lower() for t in ('<!entity','<!doctype','<script')):
        raise ValueError('unexpected markup')
    return list(recipes(ET.fromstring(body.replace('&nbsp;',' ').replace('&bull;','*'))))


def check():
    header='<div><h2>CHAPTER III A</h2></div>'
    footer='<div><h2>CHAPTER XXXVII B</h2></div>'
    record='<h3>Title</h3><div class="lg-container-b"><div class="line">2</div><div class="line">½</div></div><p class="c009">Mix <span class="pageno">Front</span>it.</p>'
    test='<body>'+record+header+record+'<p>aside</p>'+record.replace('½','some')+footer+record+'</body>'
    assert list(recipes(ET.fromstring(test)))==[(4,['Mix','it'])]
    cury=raw('8102-8.txt','b3a6863d1f23b3d25689a7573452955a0b3530e36cf6c7be81c4c32fdcd2893e').decode('latin1').splitlines()
    assert cury[1306].startswith('FOR TO MAKE GRONDEN') and cury[4891].startswith('INDEX AND GLOSSARY')
    print('Cury inclusive upper bound with notes and other recipes',len(words('\n'.join(cury[1306:4891]))))
    r=source()
    assert len({i for i,_ in r})==len(r)
    ts=[x for i,w in r for x in w]
    print('Farmer, unique blocks, tokens, initial directions, punctuation-only',len(r),len(ts),sum(len(w)>0 for i,w in r),sum(not w for i,w in r))
    for n in (25723,26176):
        k=0
        for j,(i,w) in enumerate(r,1):
            k+=len(w)
            if k>=n:
                print(n,j,i,k-n)
                break
    print('total independent count',sum(len(re.findall(r'[A-Za-z]+',' '.join(w))) for i,w in r))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['check']:
        raise SystemExit(2)
    check()
