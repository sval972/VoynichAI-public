"""Independent catalogue geometry, packing and invented paired-hit controls."""
from collections import Counter
from pathlib import Path
from hashlib import sha256
from itertools import product, combinations
from math import comb
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import csv

NOTES=Path('literature/notes')
PAPERS=Path('literature/papers')


def verified(p, h):
    assert sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h
    with p.open(encoding='ascii') as f:
        return list(csv.DictReader(f,delimiter='\t'))


def evidence():
    rows=verified(NOTES/'HERBAL_TITLE_RECORDS_20261218.tsv',
                  '1add41b8c2f5b1a6e6d97f753bf17be47b9bf72cdef20d90938028773948be97')
    geo=verified(NOTES/'BNF_HERBAL_LOCATORS_20261218.tsv',
                 'de8ba435967893b88f6a377489fb2907c1bd37d5d91cfee4a66308e76013c67e')
    families=[]
    with ZipFile(PAPERS/'BnF_Mandragore_202609_EAD.zip') as z:
        for ms,ark,fid,h,n in [
            ('17848','btv1b104651858','68842','628fbbf1b596d54c2d6d653a0547755bab20e0962113d64bdd7646b6ee31f922',177),
            ('17844','btv1b10032359h','68839','6cdc90513f6ae0c2a7a658668655e2c1b77fa526746303640be5af8be0edf87d',220)]:
            raw=(PAPERS/('Europeana_EDM_'+ark+'_20261218.xml')).read_bytes()
            assert sha256(raw).hexdigest()==h
            link,=[u for x in ET.fromstring(raw).iter() if x.tag.endswith('}isReferencedBy')
                   for u in x.attrib.values() if 'manifest.json' in u]
            assert link=='https://gallica.bnf.fr/iiif/ark:/12148/'+ark+'/manifest.json'
            tree=ET.fromstring(z.read('Mandragore/Latin/FRBNFEAD0000'+fid+'.xml'))
            ids={x.get('id') for x in tree.findall('.//c/c')
                 if x.find('dao').get('href').split('/')[2]==ark}
            relevant=[r for r in rows if r['ms']==ms and r['clean_side']=='1']
            assert len(relevant)==n
            assert sum(r['unit'] in ids for r in relevant)==(177 if ms=='17848' else 0)
            sides={r['face'] for r in relevant}
            assert len(sides)==n
            seq=[r['leaf']+s for r in geo if r['shelfmark']=='Latin '+ms for s in 'rv']
            # No compression of the physical grid across absent or excluded sides.
            hist=Counter(0 if r['direct_count_here']=='0' else 2 if int(r['direct_count_here'])>1
                         else 1 for r in relevant)
            assert (hist[1],hist[2],hist[0])==((105,12,60) if ms=='17848' else (187,6,27))
            adj=Counter(x[-1] for x,y in zip(seq,seq[1:]) if x in sides and y in sides)
            assert (adj['r'],adj['v'])==((78,77) if ms=='17848' else (94,92))
            families.append((seq,sides,{r['face']:r['direct_other_face'] for r in relevant}))
    # Existing mutual pointers only, independent of any title interpretation.
    query,source=families
    linked=[(q,s) for s,q in source[2].items() if query[2].get(q)==s]
    assert len(linked)==24
    assert Counter(x[-1]+y[-1] for x,y in linked)=={'rr':9,'rv':1,'vv':14}
    assert all(len({p[k][:-1] for p in linked})==22 for k in (0,1))
    for sides,clean,pointers in families:
        linked_sides={s for s,p in pointers.items() if p not in ('-','ambiguous') and '!' not in p}
        assert len(linked_sides)==24
        assert sum(a in linked_sides and b in linked_sides for a,b in zip(sides,sides[1:]))==3
        assert not any(set(sides[i:i+3])<=linked_sides for i in range(len(sides)-2))
    for a,b,expect in [(0,0,(24,22)),(1,1,(17,12)),(1,2,(15,11))]:
        windows=[]
        for pair in linked:
            window=set()
            for (seq,clean,_),face in zip(families,pair):
                i=seq.index(face)
                run=seq[max(i-a,0):i+b+1]
                if len(run)!=a+b+1 or not set(run)<=clean:
                    break
                window.update((len(seq),s[:-1]) for s in run)
            else:
                windows.append(window)
        assert len(query[0])!=len(source[0])
        # Directly try exclusions by ascending size, without the conflict-graph recursion.
        for k in range(len(windows),-1,-1):
            if any(sum(map(len,c))==len(set.union(*c)) for c in combinations(windows,k)):
                break
        assert (len(windows),k)==expect


def hit_bounds():
    # n disjoint pairs in a sample also containing t singleton observations.
    for n in range(1,5):
        for t in range(4):
            by_total,by_side={},{}
            for bits in product((0,1),repeat=2*n+t):
                a,b=bits[:n],bits[n:2*n]
                both=sum(x*y for x,y in zip(a,b))
                by_side.setdefault((sum(a),sum(b)),set()).add(both)
                by_total.setdefault(sum(bits),set()).add(both)
            for (a,b),counts in by_side.items():
                assert counts==set(range(max(0,a+b-n),min(a,b)+1))
            for h,counts in by_total.items():
                assert counts==set(range(max(0,h-t-n),min(n,h//2)+1))
    # Identical hit and call counts by side. Correct positions are adjacent in source.
    true=[(0,1),(4,5)]
    def scores(pred):
        return (sum(a==x for (a,b),(x,y) in zip(pred,true)),
                sum(b==y for (a,b),(x,y) in zip(pred,true)),
                sum(a==p for a,p in zip(pred,true)),sum(a+1==b for a,b in pred))
    assert scores([(0,1),(8,11)])==(1,1,1,1)
    assert scores([(0,11),(8,5)])==(1,1,0,0)
    assert scores([(8,9),(8,9)])==(0,0,0,2)
    # Idealized 21 leaves with 34 hits out of 42.
    assert {i for i in range(22) for j in range(22-i) if 2*i+j==34}==set(range(13,18))
    tail = [sum(comb(21,k) for k in range(t,22)) for t in (14,15,16)]
    assert tail == [198440,82160,27896]
    assert tail[0]*20 > 2**21 >= tail[1]*20
    assert tail[1]*40 > 2**21 >= tail[2]*40
    assert {k for k in range(3) for j in range(3-k) for t in range(21)
            if 2*k+j+t == 22} == {0,1,2}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError
    evidence()
    hit_bounds()
    print('independent roster, windows, bounds and invented controls passed')
