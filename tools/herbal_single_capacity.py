"""Metadata only. No network, scan arithmetic, subject or inscription comparison."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

BASE = Path('literature/notes')
PAPERS = Path('literature/papers')
SPECS = {
    '17848': ('68842','4722','btv1b104651858',198),
    '17844': ('68839','4806','btv1b10032359h',292)
}


def table(name, digest):
    b = (BASE / name).read_bytes().replace(b'\r\n', b'\n')
    assert sha256(b).hexdigest() == digest
    return list(csv.DictReader(b.decode('ascii').splitlines(), delimiter='\t'))


def locations(ms, book, roster):
    fid, te, ark, n = SPECS[ms]
    p = PAPERS / 'BnF_Mandragore_202609_EAD.zip'
    assert sha256(p.read_bytes()).hexdigest() == '689b61eef657b3210a2720b8de7d391afaabcc5c31f37ab3e701828099bd6dac'
    with ZipFile(p) as z:
        root = ET.fromstring(z.read(f'Mandragore/Latin/FRBNFEAD0000{fid}.xml'))
    assert sum(x.get('href','').endswith('/'+ark) for x in root.findall('archdesc/dao'))==1
    records = root.findall(".//c[@id='mdgte"+te+"']/c")
    address = {r['unit']:r['face'] for r in book}
    assert len(address)==len(book)==len(records)==n
    pointers = defaultdict(set)
    for x in records:
        face = address.pop(x.get('id'))
        assert x.findtext('did/unitid') == 'f. '+face
        dao, = x.findall('dao')
        # Drop pointers outside the specified digital object without using them.
        path = dao.get('href','')
        if path.startswith('ark:/12148/'+ark+'/'):
            assert re.fullmatch('ark:/12148/'+ark+r'/f[0-9]+', path)
            pointers[face].add(path)
    assert not address
    assert all(len(v)==1 for v in pointers.values())
    assert len(set().union(*pointers.values()))==len(pointers)
    full = {v['face'] for v in book}
    mask = {v['face'] for v in book if v['clean_side']=='1'}
    assert len(mask)==sum(v['clean_side']=='1' for v in book)
    field = [r for r in roster if r['shelfmark']=='Latin '+ms]
    assert [int(x['leaf']) for x in field]==list(range(int(field[0]['leaf']),int(field[-1]['leaf'])+1))
    named = {}
    for row in field:
        for s, key in zip('rv', ['recto_UD','verso_UD']):
            if row[key]!='-':
                for u in row[key].split(','):
                    k = 'mdgud'+re.fullmatch(r'ark:/12148/cgfbt(\d+)[a-z0-9]', u)[1]
                    assert k not in named
                    named[k]=row['leaf']+s
    assert named=={r['unit']:r['face'] for r in book}
    print(ms, 'units, indexed faces, off index in envelope, multi, other excluded, clean',
          n,len(full),2*len(field)-len(full),sum(x>1 for x in Counter(named.values()).values()),
          sum(x==1 for x in Counter(named.values()).values())-len(mask),len(mask))
    print('same-object catalogue faces / clean',len(pointers),len(mask & pointers.keys()))
    print('clean leaves, both',len({x[:-1] for x in mask}),sum(r['leaf']+'r' in mask and r['leaf']+'v' in mask for r in field))
    return mask


def classify(r):
    if r['direct_count_here']=='0':
        return 'no usable inscription'
    if r['direct_count_here']!='1':
        return 'repeated here'
    o = r['direct_other_face']
    if o=='-':
        return 'no exact other'
    if o=='ambiguous':
        return 'repeated there'
    if o.endswith('!'):
        return 'excluded there'
    return 'single key'


def face_index(f):
    # Printed foliation only, never a digitization sequence.
    return int(f[:-1])*2+int(f[-1]=='v')


def independent_max(blocks):
    """Maximum compatible subset. Also check via disconnected conflict components."""
    n=len(blocks)
    conflicts = [sum(1<<j for j,b in enumerate(blocks) if a & b) for a in blocks]
    @lru_cache(None)
    def solve(bits):
        if not bits:
            return 0
        i = bits.bit_length()-1
        return max(solve(bits ^ (1<<i)),1+solve(bits & ~conflicts[i]))
    answer=solve((1<<n)-1)
    left=set(range(n))
    total=0
    while left:
        comp={left.pop()}
        while extra:={i for i in left if any(blocks[i] & blocks[j] for j in comp)}:
            left-=extra
            comp|=extra
        assert len(comp)<=20
        for size in range(len(comp),0,-1):
            if any(len(set().union(*(blocks[j] for j in pick)))==sum(len(blocks[j]) for j in pick)
                   for pick in combinations(comp,size)):
                total+=size
                break
    assert answer==total
    return answer


def census():
    records=table('HERBAL_TITLE_RECORDS_20261218.tsv','1add41b8c2f5b1a6e6d97f753bf17be47b9bf72cdef20d90938028773948be97')
    roster=table('BNF_HERBAL_LOCATORS_20261218.tsv','de8ba435967893b88f6a377489fb2907c1bd37d5d91cfee4a66308e76013c67e')
    links=[]
    masks=[]
    for ms in SPECS:
        book=[r for r in records if r['ms']==ms]
        mask=locations(ms,book,roster)
        masks.append(set(map(face_index,mask)))
        print('clean R,V, RV, VR',sum(k%2==0 for k in masks[-1]),sum(k%2 for k in masks[-1]),
              sum(k%2==0 and k+1 in masks[-1] for k in masks[-1]),
              sum(k%2==1 and k+1 in masks[-1] for k in masks[-1]))
        keep=[r for r in book if r['clean_side']=='1']
        summary=Counter(map(classify,keep))
        print('clean options',sorted(summary.items()))
        print('unusable detail',sorted(Counter(r['status'] for r in keep if r['direct_count_here']=='0').items()))
        pairs={(r['face'],r['direct_other_face']) for r in keep if classify(r)=='single key'}
        # Same written links from the opposite-direction column only.
        others={(r['direct_other_face'],r['face']) for r in records if r['ms']!=ms
                and r['clean_side']=='1' and r['direct_other_face'] in mask}
        assert pairs==others and len(pairs)==summary['single key']==24
        assert sum(summary.values())==len(mask)
        links.append(pairs)
        f={face_index(a) for a,b in pairs}
        assert len(f)==len(pairs)
        leaves={i//2 for i in f}
        starts=[i for i in f if i-1 not in f]
        runs=Counter()
        for i in starts:
            j=i+1
            while j in f:
                j+=1
            runs[j-i]+=1
        assert sum(i*n for i,n in runs.items())==len(f)
        print('linked R V leaves runs(length:count)',sum(i%2==0 for i in f),sum(i%2 for i in f),len(leaves),sorted(runs.items()))
        print('adjacent clean rival histogram, clean opposite, other linked on opposite',
              sorted(Counter(int(i-1 in masks[-1])+int(i+1 in masks[-1]) for i in f).items()),
              sum(i^1 in masks[-1] for i in f),sum(i^1 in f for i in f))
    assert links[0]=={(y,x) for x,y in links[1]}
    aligned=[(face_index(x),face_index(y)) for x,y in sorted(links[0])]
    print('orientations',sorted(Counter(a[-1]+b[-1] for a,b in links[0]).items()))
    edges=Counter()
    for i,j in aligned:
        for x,y in aligned:
            if x-i==1:
                edges[(i%2,y-j)]+=1
    print('query steps (start parity,source step) counts',sorted(edges.items()))
    assert sum(y-j==1 for i,j in aligned for x,y in aligned if i+1==x)==2
    for name, offsets in [('single',[0]),('adjacent',[-1,0,1]),('shift',[-1,0,1,2])]:
        blocks=[]
        for pair in aligned:
            if all({x+k for k in offsets}<=masks[b] for b,x in enumerate(pair)):
                blocks.append({(b,(x+k)//2) for b,x in enumerate(pair) for k in offsets})
        print(name,len(blocks),'max mutually leaf-disjoint',independent_max(blocks))
    print('source alternatives after removing entire source leaf',
          sorted(Counter(len(masks[1]-{j,j^1}) for _,j in aligned).items()))
    return aligned


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError
    census()
