"""E2412 controls. No manuscript spelling or external input reader."""
from pathlib import Path
from hashlib import sha256
from random import Random
from string import ascii_lowercase
from collections import Counter
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_coverage import Line,OUT,need
from sheet_pair_input import scope,ROOT,roster
from sheet_pair_summary import report

PIN='1e43a6a4bb019ad285d12258fe66f20abae7f7553ec92e06ebf10729112b2f26'


def read(name,pin):
    raw=(OUT/(name+'.json')).read_bytes()
    need(sha256(raw).hexdigest()==pin)
    return json.loads(raw)


def layout(w):
    need(w in ('IT','ZL'))
    _,current=scope()
    totals=read('coverage',PIN)
    ro=read('roster',totals['roster'])['design']
    need({k:tuple(v) for k,v in ro.items()}==current)
    slots=read('exposure',totals['exposure'])
    selected=[]
    for x in slots:
        if x['w']==w:
            g,s,h,hand=ro[x['side']]
            need([g,s,h]==[x[k] for k in ('group','split','sheet')])
            selected.append((x,hand))
    return sorted(selected,key=lambda z:z[0]['source_lines'][0])


def sections():
    # One conservative section field common to synthetic, external and native layouts.
    _,current=scope()
    raw=(ROOT/'results/feasibility/hand_section_crossing.json').read_bytes()
    need(roster.oid(raw)==roster.META['results/feasibility/hand_section_crossing.json'])
    result={}
    for r in json.loads(raw)['pages']:
        need(current[r['page']][:3]==(r['group'],r['split'],r['sheet']))
        codes={z[2] for z in r['labels']}
        result[r['page']]=next(iter(codes)) if len(codes)==1 else None
    need(set(result)==set(current))
    return result


def overlay(w,design,tokens,section):
    # One fresh token per original slot, including opaque dropped slots.
    tokens=iter(tokens)
    out=[]
    for x,hand in design:
        need(x['w']==w)
        vals=[next(tokens) for i in range(x['slots'])]
        slots=tuple(t if i in x['usable'] else None for i,t in enumerate(vals))
        out.append(Line('control',x['side'],x['group'],x['split'],x['sheet'],x['fold'],
                        hand,section[x['side']],None,x['source_lines'][0],x['address'],x['kind'],x['rule'],slots))
    need(next(tokens,None) is None)
    return out


def perturb(words,mode):
    r=Random('E2412-noise-'+mode)
    out=words.copy()
    if mode=='spelling':
        for i,x in enumerate(words):
            if r.randrange(10)==0:
                j=r.randrange(len(x))
                c=r.choice([c for c in 'abcde' if c!=x[j]])
                out[i]=x[:j]+c+x[j+1:]
    elif mode=='spacing':
        # Move a space by one letter, keeping both words nonempty and slot count fixed.
        for i in range(0,len(out)-1,2):
            if r.randrange(5):
                continue
            a,b=out[i:i+2]
            shifts=[j for j in (len(a)-1,len(a)+1) if 0<j<len(a+b)]
            if shifts:
                j=r.choice(shifts)
                out[i:i+2]=[(a+b)[:j],(a+b)[j:]]
    else:
        raise ValueError
    return out


def invented(n,arm,seed):
    """Repetition null or transferable pair planted inside a shared edge class."""
    rng=Random(seed)
    bank=['a'+x+y+'b' for x in 'abcdef' for y in 'abcdef']
    out=[]
    for i in range(n):
        if arm=='repeat':
            out.append(rng.choice(out[-8:]) if i and rng.randrange(6)==0 else rng.choice(bank))
        elif arm=='link':
            out.append(bank[(bank.index(out[-1])+1)%len(bank)] if i%2 else rng.choice(bank))
        else:
            raise ValueError
    return out


def checks():
    words=invented(200,'link',1234)
    sp=perturb(words,'spacing')
    assert len(sp)==len(words) and all(sp) and ''.join(sp)==''.join(words) and words!=sp
    mod=perturb(words,'spelling')
    assert list(map(len,mod))==list(map(len,words)) and mod!=words
    for w in ('IT','ZL'):
        d=layout(w)
        n=sum(x['slots'] for x,h in d)
        rows=overlay(w,d,invented(n,'repeat',1234),sections())
        for a in ('strict','local'):
            expected=read('coverage',PIN)[a][w]
            for f in range(5):
                assert sum(len(x.pairs(a)) for x in rows if x.fold==f)==expected['folds'][f]['pairs']
        print(w,len(d),n,'strict and local match all five folds')
    # Tiny timing projection on invented records only. This is not calibration.
    for arm in ('link','repeat'):
        start=time.process_time()
        words=invented(1000,arm,623)
        rows=[]
        for i in range(100):
            h='p'+str(i//4)
            rows.append(Line('mock',h,h,'train',h,(i//4)%5,'1','h',None,i,str(i),'P0',
                             'strict',tuple(words[i*10:i*10+10])))
        v=report(rows,'strict',resamples=200)
        assert v['support']['all']['n']==900
        print(arm,'invented',round(v['support']['all']['gain'],5),
              'seconds',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['check']:
        raise SystemExit(2)
    checks()
