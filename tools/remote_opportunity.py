"""Strict E2412 inventory. No forecasts or target comparisons."""
from pathlib import Path
import sys,json
from itertools import groupby
from collections import Counter,defaultdict
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_coverage as cov, sheet_pair_layouts as lay, sheet_pair_input as source
from sheet_pair_model import catalog,one,ABC
need=source.need
OUT=source.ROOT/'reports/remote_word'

def native():
    d,f=cov.plan()
    pin=lay.read('coverage',lay.PIN)
    ro=lay.read('roster',pin['roster'])
    need({k:tuple(v) for k,v in ro['design'].items()}==d and ro['folds']==f)
    need({k:tuple(v) for k,v in ro['sources'].items()}==source.VERSIONS)
    need(tuple(ro['snapshot_attributes'])==source.ID and ro['split_sha256']==source.gate.SOURCE_SHA256)
    need(ro['metadata']==source.roster.META)
    prior=lay.read('exposure',pin['exposure'])
    sec=lay.sections()
    observed,rows=source.read()
    need(observed==d)
    lines,exp=cov.project(rows,f)
    need(exp==prior)
    seen=set()
    for x in lines:
        need((x.w,x.loc) not in seen and d[x.page]==(x.group,x.split,x.sheet,x.hand) and x.fold==f[x.sheet])
        seen.add((x.w,x.loc))
    return [replace(x,section=sec[x.page]) for x in lines]

def byline(rows,abc=ABC):
    for page,block in groupby(catalog(rows,'strict',abc),key=lambda v:v[0].page):
        past=set()
        prior=set()
        for row,ids in block:
            yield row,ids,tuple(sorted(past))
            past.update(prior)
            prior={row.slots[i] for i in ids}

def address(x,i):
    return x.page,x.loc,x.kind,len(x.slots),i

def sites(rows):
    vocab=defaultdict(set)
    for x in rows:
        vocab[x.page].update(x.slots[i] for i in x.ids('strict'))
    support=defaultdict(set)
    for p,bank in vocab.items():
        for word in bank:
            if any(word!=w and not one(word,w) for w in bank):
                support[p].add(word)
    folds={x.page:x.fold for x in rows}
    available={f:set().union(*(s for p,s in support.items() if folds[p]!=f)) for f in set(folds.values())}
    out={}
    for x,ids,past in byline(rows):
        ok=not available[x.fold].isdisjoint(past)
        for i in ids:
            if i+1 in ids:
                out[address(x,i)]=(x.sheet,x.split,bool(past),ok)
    # Rebuild the opportunity and direct donor condition by test fold and type.
    check={}
    for page,block in groupby(sorted(rows,key=lambda x:(x.page,x.order)),key=lambda x:x.page):
        items=list(block)
        for j,x in enumerate(items):
            words={u.slots[t] for u in items[:max(0,j-1)] for t in u.ids('strict')}
            for a in words:
                k=x.fold,a
                if k not in check:
                    check[k]=any(folds[p]!=x.fold and a in bank and
                                 any(b!=a and not one(b,a) for b in bank) for p,bank in vocab.items())
            for t in x.pairs('strict'):
                need(out[address(x,t)]==(x.sheet,x.split,bool(words),any(check[x.fold,a] for a in words)))
    return out

def count(lines):
    maps={w:sites([x for x in lines if x.w==w]) for w in ('IT','ZL')}
    shared=set.intersection(*(set(x) for x in maps.values()))
    def sumset(d):
        return [len(d),len({v[0] for v in d})]
    result={}
    for name,bank in [*maps.items(),('common',{k:(maps['IT'][k][0],maps['IT'][k][1],
                            all(b[k][2] for b in maps.values()),all(b[k][3] for b in maps.values())) for k in shared})]:
        result[name]={}
        for split in ('all','train','validation'):
            a=[v for v in bank.values() if split=='all' or v[1]==split]
            result[name][split]=[sumset(a),sumset([v for v in a if v[2]]),sumset([v for v in a if v[3]])]
    return result

def checks():
    def toy(i,v,page='p',rule='strict'):
        return cov.Line('IT',page,page,'train',page,int(page!='p'),'1','H','A',i,page+'.'+str(i),'P0',rule,tuple(v))
    rows=[toy(1,['aaa','aba']),toy(10,['ab','bd']),toy(11,['cc','cd',None,'aa','ab']),
          toy(14,['aa','ba']),toy(16,['zz','aa']),toy(1,['aaa','ccc'],'q')]
    m=sites(rows)
    need(not m[address(rows[1],0)][2] and m[address(rows[2],0)][3] and len(m)==7)
    for i in [1,2,3,4]:
        mutated=[replace(x,slots=tuple('ee' if t and x.page=='p' and x.order>=rows[i].order else t for t in x.slots)) for x in rows]
        need(sites(mutated)[address(rows[i],0)]==m[address(rows[i],0)])
    rows[1]=replace(rows[1],rule='short')
    need(sites(rows)[address(rows[2],0)][3])
    rows[-1]=replace(rows[-1],slots=('aaa','aba'))
    need(not sites(rows)[address(rows[2],0)][3])
    rows[0]=replace(rows[0],rule='uncertain')
    need(not sites(rows)[address(rows[2],0)][2])
    print('verified gaps, line separation, future, support and near-only donor')

def write(path,obj):
    payload=(json.dumps(obj,sort_keys=True,allow_nan=False,indent=1)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.part')
    need(not path.exists())
    with tmp.open('xb') as f:
        f.write(payload)
    tmp.rename(path)

if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in (['check'],['count']):
        raise SystemExit(2)
    checks()
    if sys.argv[1]=='count':
        result=count(native())
        saved=lay.read('coverage',lay.PIN)['strict']
        for w in ('IT','ZL'):
            for k,(old,eligible,supported) in result[w].items():
                need(old==[saved[w][k]['pairs'],saved[w][k]['sheets']])
        write(OUT/'inventory.json',result)
        print(result)
