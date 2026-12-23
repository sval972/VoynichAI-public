"""Independent verifier of normalized edges, donor rankings and transfers."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product, combinations
from math import comb,prod
from pathlib import Path
from unicodedata import category, normalize
import re,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_prefix_discovery as m


def parse(s):
    words={'N':[],'A':[]}
    texts={'N':{},'A':{}}
    for block in s.decode().strip().split('\n\n'):
        a,b,*lines=block.splitlines()
        i=int(a.split()[-1])
        p='A' if i>=2925 else 'N'
        txt=b.split(' = ',1)[1]
        texts[p][i]=normalize('NFC',txt.lower())
        row=[]
        cursor=0
        for line in lines:
            f=line.split('\t')
            assert f[0]==str(len(row)+1)
            end=cursor+len(f[1])
            assert txt[cursor:end]==f[1]
            w=normalize('NFC',txt[cursor:end].lower())
            ok=all(category(c).startswith('L') for c in w) and re.fullmatch(
                r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',f[9])
            row.append((w if ok else None,cursor,end))
            cursor=end+int(txt[end:end+1]==' ')
        assert cursor==len(txt)
        for j,(left,right) in enumerate(zip(row,row[1:]),2):
            if left[0] and right[0] and left[2]+1==right[1]:
                words[p].append((i,j,left[0],right[0]))
    return words,texts


def entries(data,c,restricted=False):
    def cut(w):
        if w[0]==c and (not restricted or (len(w)>1 and w[1] in 'aeiouáéíóú')):
            return w[1:]
        return w
    result=[]
    for s,j,w,a in data:
        x,y=cut(w),cut(a)
        if y and (not restricted or y[0] in 'aeiouáéíóú'):
            result.append((s,j,w,x,y,int(len(y)<len(a))))
    return result


def prune(items,unique):
    if not unique:
        return items
    seen={}
    for r in items:
        k=r[3:5]
        seen[k]=None if k in seen else r
    return [r for r in seen.values() if r]


def matrix(items,full=False):
    g=defaultdict(Counter)
    for _,_,a,l,b,h in items:
        g[b][l if full else a[-1],h]+=1
    return g


def parts(g):
    # A signed count of discordant marked/plain pairs per category.
    result={}
    sums=Counter()
    for b,t in g.items():
        n=t.total()
        h=sum(z for (a,f),z in t.items() if f)
        if 0<h<n:
            result[b]={a:F(t[a,1]*(n-h)-t[a,0]*h,n) for a in {a for a,f in t}}
            sums.update(result[b])
    return result,sums


def select(d):
    vals=[c for c in d if d[c]>0]
    if not vals:
        return set(),set(),[]
    best=max(d[c] for c in vals)
    winners=sorted(c for c in vals if d[c]==best)
    return set(vals),set(winners) if len(winners)==1 else set(),winners


@lru_cache(None)
def lr(n,mk,y,t):
    j=max(0,mk+y-n)
    w=comb(y,j)*comb(n-y,mk-j)
    uniform=w
    tilted=w<<j
    while j<min(y,mk):
        w,r=divmod(w*(y-j)*(mk-j),(j+1)*(n-y-mk+j+1))
        assert not r
        j+=1
        uniform+=w
        tilted+=w<<j
    return F(uniform<<t,tilted)


def table(t,cue):
    z=[0,0,0,0]
    for (a,f),cnt in t.items():
        z[2*(a in cue)+f]+=cnt
    a,b,c,d=z
    return sum(z),b+d,c+d,d


def verify(s,configs):
    rs=[lr(*x) for x in configs]
    total=prod(rs,start=F(1))
    best=max([F(1)]+rs)
    assert s['exact']==m.digest(total)
    assert s['reduced_positive']==(total>best)
    assert [s[k] for k in ('gain','largest','reduced')]==list(map(m.bit,(total,best,total/best)))
    assert s['bases']==len(rs) and s['slots']==sum(x[0] for x in configs)
    assert s['marks']==sum(x[1] for x in configs)
    assert s['variable']==sum(min(y,n-y,i,n-i)>0 for n,i,y,t in configs)
    assert [s[k] for k in ['positive','negative','zero']]==[sum(r>1 for r in rs),sum(r<1 for r in rs),rs.count(1)]
    return total


def donors(data,stored):
    candidates=set(a[0] for *_,a in data if a[1:])
    for mode in ('unique','all'):
        results=[{},{}]
        for c in candidates:
            g=matrix(prune(entries(data,c),mode=='unique'))
            bybase,tot=parts(g)
            full=select(tot)
            configs=[[],[]]
            for b,t in g.items():
                held=select({a:tot[a]-bybase[b].get(a,0) for a in tot}) if b in bybase else full
                for j in (0,1):
                    configs[j].append(table(t,held[j]))
            for j,key in enumerate(('set','single')):
                details=stored[mode+'_'+key]['details'][c]
                assert sorted(full[j])==details['fitted'] and full[2]==details['maxima']
                results[j][c]=verify(details,configs[j])
                if not j and mode=='unique' and c in stored['positive_cells']:
                    assert sorted([list(t) for t in configs[j] if lr(*t)>1])==stored['positive_cells'][c]
        for rat,name in zip(results,('set','single')):
            obj=stored[mode+'_'+name]
            assert set(obj['order'])==candidates
            r=sorted(rat.values(),reverse=True)
            assert [rat[c] for c in obj['order']]==r
            assert obj['winner']==(obj['order'][0] if r[0]>1 and r.count(r[0])==1 else None)
            for c,z in rat.items():
                assert obj['details'][c]['first']==r.index(z)+1
                assert obj['details'][c]['last']==len(r)-r[::-1].index(z)


def transfers(data,txt,dst):
    for label,s in dst.items():
        d,c,openings,mode,how=label.split('/')
        r='N' if d=='A' else 'A'
        full=how=='word'
        source,target=(entries(data[p],c,openings=='vowel') for p in (d,r))
        train,test=(prune(v,mode=='unique') for v in (source,target))
        cues=select(parts(matrix(train,full))[1])
        chosen=set('aeiouáéíóú') if how=='vowels' else cues[int(how=='single')]
        assert s['cue_count']==len(chosen)
        if not full:
            assert s['cue']==sorted(chosen)
        known=[{x[j] for x in source} for j in (2,3,4)]
        text=set(txt[d].values())
        sets=defaultdict(list)
        for x in test:
            sets['full'].append(x)
            novel=x[4] not in known[2]
            sets['new' if novel else 'seen'].append(x)
            if txt[r][x[0]] not in text:
                sets['unduplicated'].append(x)
            for j,title in enumerate(('literal','stripped')):
                if x[j+2] not in known[j]:
                    sets[title].append(x)
                    if novel:
                        sets[title+'_new'].append(x)
        sets['recount']=prune([x for x in target if txt[r][x[0]] not in text],mode=='unique')
        if 'recount' not in s:
            assert sets['unduplicated']==sets['recount']
        for key in ('full','seen','new','literal','literal_new','stripped','stripped_new','unduplicated','recount'):
            if key in s:
                verify(s[key],[table(t,chosen) for t in matrix(sets[key],full).values()])
        if 'drop' in s:
            counts=Counter(x[3] for x in test)
            most=max(counts.values())
            assert most==s['drop']['max_slots']
            vals=[]
            for a in counts:
                if counts[a]==most:
                    g=matrix((x for x in test if x[3]!=a),full)
                    vals.append(m.bit(prod((lr(*table(t,chosen)) for t in g.values()),start=F(1))))
            assert [min(vals),max(vals)]==s['drop']['after_top']


def toys():
    for n in range(10):
        for mk,y in product(range(n+1),repeat=2):
            labels=[sum(i<y for i in s) for s in combinations(range(n),mk)]
            for t in set(labels):
                assert lr(n,mk,y,t)==m.odds(n,mk,y,t)==F(len(labels)<<t,sum(2**v for v in labels))
    assert m.ranked({})['winner'] is None
    assert m.rules(Counter(a=2,b=2),{})[1]==set()
    assert m.rules(Counter(a=0,b=-2),{})[0]==set()
    # A lexical lookup or a productive change realizes the same observations.
    roots=['de','fa','bo','ku']
    pairs=[(1,j,left,('x' if left=='pa' else '')+b)
           for j,(b,left) in enumerate(product(roots,['pa','rs']))]
    book={b:{'pa':'x'+b,'rs':b} for b in roots}
    assert pairs==[(s,j,l,book[r.removeprefix('x')][l]) for s,j,l,r in pairs]
    assert all(int(l=='pa')==int(w.startswith('x')) for s,j,l,w in pairs)
    assert dict(m.held(list(m.slots(pairs,'x'))))['set'][1]==F(4,3)**4
    skew=pairs+[(2,i,'rs','ku') for i in range(1000)]+[(3,1,'pw','xl')]
    cells=list(m.slots(skew,'x'))
    q=dict(m.held(cells))['set']
    assert q[1]==F(4,3)**3*F(2004,1003) and q[0]['zero']==1
    assert m.choose(cells,'unique')==prune(entries(skew,'x'),True)
    assert m.exposure({'N':pairs,'A':pairs},{'N':{1:'z',2:'z'},'A':{3:'z'}})['common_pairs']==2
    for whole in (True,False):
        cue=m.rules(m.fit(m.cells(cells),whole)[0],{})[0]
        brute=[m.score([t for t in cells if t[3]!=a],cue,whole)['gain'] for a in {t[3] for t in cells}]
        assert m.influence(cells,cue,whole)['worst']==min(brute)
    many=[(1,j,left,('x' if left in ('pa','pe') else '')+b)
          for j,(b,left) in enumerate(product(roots,['pa','pe','rs','rt']))]
    scores=dict(m.held(list(m.slots(many,'x'))))
    assert scores['set'][1]>1 and scores['single'][1]==1
    assert scores['single'][0]['tied_maxima']==4
    special=[(1,1,'x','x'),(2,1,'x','xx'),(3,1,'xx','xxx')]
    assert list(m.slots(special,'x'))==[(2,1,'x','','x',1),(3,1,'xx','x','xx',1)]
    k=m.influence(list(m.slots(pairs,'x')),{'a'},False)
    assert k['worst']==0
    assert m.nominate([])['unique_set']['winner'] is None
    raw=b'# sent_id = 906\n# text = O xx. A\n1\tO\to\tP\t_\t_\t0\t_\t_\t_\n2\txx\tx\tZ\t_\t_\t1\t_\t_\tSpaceAfter=No\n3\t.\t.\t_\t_\t_\t0\t_\t_\t_\n4\tA\ta\t_\t_\t_\t0\t_\t_\t_\n'
    original=m.inputs(raw)
    assert len(original[0]['N'])==1 and original==m.inputs(raw.replace(b'\tx\tZ\t_\t_',b'\tbogus\tA\tQ\tForm=HPref'))
    assert original[:2]==parse(raw)
    # All overlapping assignments. Omission must agree with literal refitting.
    for bits in product((0,1),repeat=6):
        tail=['xa' if h else 'a' for h in bits]
        line=['x','v','xb',tail[0],'z',tail[1],tail[2],'b',tail[3],'e',tail[4],tail[5]]
        for unique in (False,True):
            slots=lambda z:prune(entries([(0,j,l,r) for j,(l,r) in enumerate(zip(z,z[1:]))],'x'),unique)
            before=slots(line)
            x=m.cells(before)
            for b,group in x.items():
                if b.startswith('x'):
                    continue
                alt=[w if i==0 or w.removeprefix('x')!=b else b if w.startswith('x') else 'x'+b for i,w in enumerate(line)]
                after=slots(alt)
                view=lambda a:[(s,j,l[-1],k,b0,h) for s,j,l,k,b0,h in a if b0!=b]
                assert view(before)==view(after)
                for whole in (False,True):
                    fitted=m.fit(x,whole)
                    expected=select(parts(matrix([r for r in after if r[4]!=b],whole))[1])
                    assert m.rules(fitted[0],fitted[1].get(b,{}))==expected
    seq=many+pairs*7+[(3,1,'tt','r')]
    trans=dict(zip(sorted({c for _,_,l,w in seq for c in l+w}),reversed('abcdefghijklmnopqrstuvwxy')))
    swap=lambda w:''.join(trans[c] for c in w)
    alt=[(s,j,swap(l),swap(r)) for s,j,l,r in seq]
    one,two=m.nominate(seq),m.nominate(alt)
    for mode in ['all_set','all_single','unique_set','unique_single']:
        assert two[mode]['winner']==trans.get(one[mode]['winner'])
        for c,d in one[mode]['details'].items():
            e=two[mode]['details'][trans[c]]
            assert sorted(map(swap,d['fitted']))==e['fitted']
            assert all(e[k]==d[k] for k in ('first','last','exact','positive','negative'))
    assert m.ranked({'a':({},F(3),[]),'b':({},F(3),[])})['winner'] is None
    print('exact enumeration, inversion, ties, lexical rivalry, overlap, relabeling passed')


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['invented']:
        toys()
    elif sys.argv[1:]==['verify']:
        data,txt,_=m.get()
        assert parse(m.TRAIN.read_bytes())==(data,txt)
        saved=m.read('donors')
        for p in m.POOLS:
            donors(data[p],saved[p])
            print('donor verified',p,flush=True)
        transfers(data,txt,m.read('transfer'))
        print('transfer verified')
    else:
        raise ValueError
