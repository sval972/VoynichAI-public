"""Local invented-only rehearsal. No connection, file or record parameters from the command line."""
import ctypes
import ctypes.wintypes as wt
import itertools
import json
import os
import random
import re
import sqlite3
import sys
import threading
import time
from copy import deepcopy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import producer
import batch
import audit_batch

T0=time.monotonic()
SIGN='abcdefghijklmnopqrstuvxyz'


def stats():
    class PM(ctypes.Structure):
        _fields_=[('cb',wt.DWORD),('faults',wt.DWORD),('peak',ctypes.c_size_t),('other',ctypes.c_size_t*7)]
    pm=PM()
    pm.cb=ctypes.sizeof(pm)
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(pm),pm.cb)
    assert pm.peak>0
    return round(time.process_time(),3),round(time.monotonic()-T0,3),pm.peak


def guard():
    while True:
        cpu,wall,peak=stats()
        if cpu>=45 or wall>=90 or peak>=256*2**20:
            os._exit(76)
        time.sleep(.08)


def supply(db, rows, exclusions):
    # Only invented metadata. Preflight the full allowlist BEFORE any row decoding.
    assert db.execute('pragma database_list').fetchall()==[(0,'main','')]
    assert rows and all(v in ('toyIT','toyZL') and loc.startswith('toy.') and
                        group.startswith('invented') and part in ('train','validation') and
                        h.startswith('sheet') and 3<=size<=14 and loc not in exclusions
                        for v,loc,group,part,h,size in rows)
    assert len({row[0] for row in rows})==1
    assert len({row[1] for row in rows})==len(rows)
    for v,loc,g,part,h,size in rows:
        assert db.execute('select grp,split,ok from toy where v=? and loc=?',(v,loc)).fetchall()==[(g,part,1)]
    result=[]
    for v,loc,g,part,h,size in rows:
        value,=db.execute('select payload from toy where v=? and loc=? and grp=? and split=?',
                          (v,loc,g,part)).fetchone()
        row=json.loads(value)
        assert row['v']==v and row['loc']==loc and row['version']=='synthetic'
        assert row['flags']==[] and row['gaps']==['certain']*(size-1)
        words=row['tokens']
        assert isinstance(words,list) and len(words)==size and all(re.fullmatch('[a-vx-z]+',w) for w in words)
        assert row['normalized']=='.'.join(words)
        result.append((h,tuple(words)))
    return result


def mock(lines):
    db=sqlite3.connect(':memory:')
    db.execute('create table toy (v,loc,trans,grp,split,ok,payload,primary key (v,loc,trans))')
    rows=[]
    for i,(h,words) in enumerate(lines):
        loc='toy.'+str(i+2)
        part='train' if i%2 else 'validation'
        meta=('toyIT',loc,'invented'+h,part,h,len(words))
        rows.append(meta)
        payload=dict(v=meta[0],loc=loc,version='synthetic',flags=[],tokens=words,
                     gaps=['certain']*(len(words)-1),normalized='.'.join(words))
        db.execute('insert into toy values (?,?,?,?,?,?,?)',(*meta[:2],'',*meta[2:4],1,json.dumps(payload)))
    # Off-roster and other-reading payloads cannot be decoded.
    db.execute("insert into toy values ('toyIT','toy.0','','reserved','final',0,'broken')")
    db.execute("insert into toy values ('toyZL','toy.2','','reserved','final',0,'broken')")
    return db,rows


def verify(lines, mode=None):
    flat=tuple((h,w) for h,row in lines for w in row)
    size=0
    prod=0.0
    def transfer():
        nonlocal size,prod
        t=time.process_time()
        for tag,obj in batch.compute(flat):
            # Only invented proof material crosses this in-memory boundary.
            size+=len(json.dumps([tag,obj],separators=(',',':')))
            prod+=time.process_time()-t
            if mode=='missing' and tag==('sheet','sheet0'):
                continue
            if mode=='change' and tag=='summary':
                obj=deepcopy(obj)
                obj['word'][0][-1]+=1
            yield tag,obj
            t=time.process_time()
    trace=transfer()
    t=time.process_time()
    result=audit_batch.audit(lines,trace)
    return result,round(prod,3),round(time.process_time()-t-prod,3),size


def test():
    lines=[('sheet0',('a','a','aa')),('sheet1',('ab','bc','cc'))]
    db,rows=mock(lines)
    def bad(fn):
        try:
            fn()
        except (AssertionError,ValueError,TypeError,KeyError):
            return
        raise AssertionError('fault accepted')
    assert supply(db,rows,set())==lines
    bad(lambda:supply(db,rows,{'toy.3'}))
    bad(lambda:supply(db,rows+rows[:1],set()))
    bad(lambda:supply(db,[rows[0],(*rows[1][:3],'final',*rows[1][4:])],set()))
    db.execute("insert into toy select v,loc,'other',grp,split,ok,'broken' from toy where loc='toy.2' and v='toyIT'")
    bad(lambda:supply(db,rows,set()))
    db.execute("delete from toy where trans='other'")
    def amend(k,v):
        d=json.loads(db.execute("select payload from toy where loc='toy.3'").fetchone()[0])
        d[k]=v
        db.execute("update toy set payload=? where loc='toy.3'",(json.dumps(d),))
        bad(lambda:supply(db,rows,set()))
        db.rollback()
    db.commit()
    for k,v in [('version','changed'),('tokens',['aa','bb','?']),('gaps',['certain','uncertain']),
                ('flags',['unclear']),('normalized','other'),('tokens',['aa'])]:
        amend(k,v)
    db.execute("delete from toy where loc='toy.3'")
    bad(lambda:supply(db,rows,set()))
    db.close()
    for m in ('missing','change'):
        bad(lambda:verify(lines,m))
    # Independent direct deletion of every occurrence, including repeated words.
    samples=0
    for length in range(1,5):
        for words in itertools.product(('a','b','ab','aa'),repeat=length):
            lines=[('sheet'+str(i%2),(w,)) for i,w in enumerate(words)]
            result=verify(lines)[0]
            n=len(set(''.join(words)))
            for kind in ('word','sheet'):
                all_cases=[]
                for i in range(length if kind=='word' else min(length,2)):
                    retained=[w for j,w in enumerate(words) if (j if kind=='word' else j%2)!=i]
                    z=producer.inspect(retained,n)
                    all_cases.append(batch.compact(z))
                    if not retained:
                        assert z['state']=='vacuous'
                    if z['n']<n and any(len(w)>1 for w in retained):
                        assert z['state']=='compound'
                assert batch.hist(all_cases)==result[kind]
                samples+=len(all_cases)
    for n in (19,20,21,22,23,24,25):
        z=producer.inspect(list(SIGN[:n]))
        for k in (20,22,24):
            assert producer.classify(z,k)==('excluded' if n>k else 'covered')
    for code in [('a','b','c'),('ab','c','d')]:
        flat=tuple(('sheet'+str(i%3),''.join(word)) for i,word in enumerate(
            itertools.chain.from_iterable(itertools.product(code,repeat=j) for j in (1,2,3))))
        evidence=list(batch.compute(flat))
        lines=[(s,(w,)) for s,w in flat]
        assert any(tag[0]=='block' for tag,_ in evidence)
        summary=audit_batch.audit(lines,evidence)
        n=summary['full'][0]
        values=[]
        for i in range(len(flat)):
            subset=[w for j,(h,w) in enumerate(flat) if j!=i]
            values.append(batch.compact(producer.inspect(subset,n)))
        assert batch.hist(values)==summary['word']
        samples+=len(flat)
        bad(lambda:audit_batch.audit(lines,[(t,v) for t,v in evidence if t[0]!='block']))
        block=next(row for row in evidence if row[0][0]=='block')
        bad(lambda:audit_batch.audit(lines,evidence[:-1]+[block,evidence[-1]]))
    print('deletions',samples,'faults and thresholds passed',stats())


def generate(nlines,ntokens,nsheets,seed,flavor):
    rng=random.Random(seed)
    lengths=[ntokens//nlines+int(i<ntokens%nlines) for i in range(nlines)]
    tokens=[]
    for i in range(ntokens):
        if flavor=='dense':
            w=''.join(rng.choices(SIGN,k=rng.randrange(4,10)))
        elif flavor=='rare':
            w=''.join(rng.choices(SIGN[:-1],k=rng.randrange(4,10)))
            if i==0:
                w=SIGN[-1]+w
        else:
            a=SIGN[:-1]
            w=''.join(rng.choices(a,k=rng.randrange(4,10))).replace('a','az')
        tokens.append(w)
    it=iter(tokens)
    return [('sheet'+str(i%nsheets),tuple(next(it) for _ in range(t))) for i,t in enumerate(lengths)]


def run(label,shape,flavor):
    truth=generate(*shape,5122026,flavor)
    db,rows=mock(truth)
    db.execute('pragma query_only=on')
    projected=supply(db,rows,{'toy.0'})
    assert truth==projected
    db.close()
    result,prod,audit,volume=verify(projected)
    print(label,flavor,shape,result['full'][:5],prod,audit,volume,len(json.dumps(result)),stats(),flush=True)


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    threading.Thread(target=guard,daemon=True).start()
    mode,=sys.argv[1:]
    if mode=='test':
        test()
    elif mode=='pilot':
        for f in ('dense','rare','compound'):
            run('pilot',(20,140,10),f)
    elif mode in ('IT','ZL','IT-herbal','ZL-herbal'):
        shape={'IT':(163,1154,29),'ZL':(46,315,18),
               'IT-herbal':(97,502,17),'ZL-herbal':(29,149,10)}[mode]
        run(mode,shape,'dense')
    else:
        raise ValueError
