"""Stage engine. Internal files and diagnostic messages stay in local custody."""
import ctypes
import ctypes.wintypes as wt
import json
import os
import shutil
import threading
import time
from collections import Counter

import limits as L
import projection
from records import pack,seal,sha,filehash,regular,strict,need

FILES={'custody':['observations'],
       'produce':[s+'.proof' for s in L.SCOPES]+['producer'],
       'audit':['aggregate']}


def resources():
    class PM(ctypes.Structure):
        _fields_=[('cb',wt.DWORD),('faults',wt.DWORD),('peak',ctypes.c_size_t),('rest',ctypes.c_size_t*7)]
    pm=PM()
    pm.cb=ctypes.sizeof(pm)
    need(ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(pm),pm.cb) and pm.peak>0)
    return time.process_time(),pm.peak


class Budget:
    def __init__(self,directory,stage,t0):
        self.root=directory
        self.start=t0
        self.limit=L.CPU[stage]
        self.prior=0
        self.last=0
        self.bytes=0

    def check(self,force=False):
        cpu,peak=resources()
        elapsed=time.monotonic()-self.start
        if force or elapsed-self.last>=0.2:
            self.bytes=sum(p.stat().st_size for p in self.root.iterdir()) if self.root.is_dir() else 0
            self.last=elapsed
        need(cpu<self.limit and peak<L.MEMORY and self.prior+elapsed<L.WALL and self.bytes<L.STORAGE)
        return dict(cpu=cpu,peak=peak,wall=elapsed,bytes=self.bytes)

    def watch(self,done):
        try:
            while not done.wait(.1):
                self.check(True)
        except BaseException:
            os._exit(76)


def read_history(root,stage,subject):
    wanted=set()
    parent=''
    wall=0
    for previous in L.STAGES[:L.STAGES.index(stage)]:
        start=previous+'.start'
        end=previous+'.seal'
        wanted.update([start,end,*FILES[previous]])
        b=regular(root/start).read_bytes()
        need(b==pack(dict(stage=previous,subject=subject,parent=parent)))
        e=regular(root/end).read_bytes()
        v=strict(e)
        need(set(v)=={'stage','subject','parent','start','files','resources'})
        need((v['stage'],v['subject'],v['parent'],v['start'])==(previous,subject,parent,sha(b)))
        need(v['files']=={f:filehash(regular(root/f)) for f in FILES[previous]})
        r=v['resources']
        need(set(r)=={'wall','cpu','bytes','peak'} and 0<=r['cpu']<L.CPU[previous])
        need(0<r['peak']<L.MEMORY and 0<r['bytes']<L.STORAGE and r['wall']>=0)
        wall+=r['wall']
        parent=sha(e)
    need(wall<L.WALL)
    return wanted,parent,wall


def words_ok(rows,obs):
    need(type(obs) is list and len(rows)==len(obs))
    for r,words in zip(rows,obs):
        need(type(words) is list and len(words)==r['words'])
        need(all(type(w) is str and w and set(w)<=set('abcdefghijklmnopqrstuvxyz') for w in words))
        need(sum(map(len,words))==r['width'])


def typed(tag,z):
    if type(tag) is list:
        a,b=tag
        tag=(a,tuple(b) if a=='block' else b)
    if tag!='summary':
        for p in z['proof'].values():
            if p['packs'] is not None:
                p['packs']=tuple(tuple(map(tuple,part)) for part in p['packs'])
    return tag,z


def readproof(file,check):
    with regular(file).open('rb') as f:
        for line in f:
            check()
            yield typed(*strict(line))


def emit(file,flat,check):
    import batch
    last=None
    with file.open('xb') as f:
        for tag,z in batch.compute(flat):
            check()
            need(last is None)
            data=pack([tag,z])
            need(f.write(data)==len(data))
            if tag=='summary':
                last=z
        need(last is not None)
        f.flush()
        os.fsync(f.fileno())
    return last


def public(summaries,shapes):
    need(set(summaries)==set(L.SCOPES))
    for s,d in summaries.items():
        need(set(d)=={'full','words','forced','saturated','all_saturated','word','sheet'})
        need(type(d['words']) is int and d['words']==shapes[s][1])
        n=d['full'][0]
        need(type(n) is int and 1<=n<=25)
        need(type(d['saturated']) is int and 0<=d['saturated']<=n)
        need(d['all_saturated'] is (d['saturated']==n))
        need(set(d['forced'])<={'literal','packing','one','open'})
        need(all(type(v) is int and v>0 for v in d['forced'].values()) and sum(d['forced'].values())==n)
        need(d['full'][5]==0 and d['full'][4]!='vacuous')
        for k,m in [('word',d['words']),('sheet',shapes[s][2]),('full',1)]:
            rows=d[k] if k!='full' else [d[k]+[1]]
            need(sum(t[-1] for t in rows)==m)
            for a,r,lo,hi,state,lost,p,q,u,v,freq in rows:
                need(all(type(x) is int for x in (a,r,lo,hi,lost,freq)))
                need(freq>0 and 0<=r<=lo<=hi<=a<=n and lost==n-a)
                need(state in ('literal','compound','unresolved','vacuous'))
                need((a==0)==(state=='vacuous') and (state!='literal' or lo==a))
                for budget,result in zip((20,22,24,n-1),(p,q,u,v)):
                    expected=('vacuous' if not a else 'excluded' if lo>budget else
                              'covered' if hi<=budget else 'unresolved')
                    need(result==expected)
    main=[summaries[w]['full'][4] for w in ('IT','ZL')]
    joint='defeated' if 'compound' in main else 'supported' if main==['literal']*2 else 'unresolved'
    return dict(joint=joint,scopes=summaries)


def execute(stage,root,subject,rows,shapes,database,budget,rebind):
    """One process per stage. Only custody receives a database path."""
    need(stage in L.STAGES and (database is not None)==(stage=='custody'))
    need(shutil.disk_usage(root.parent).free>=L.RESERVE)
    if stage=='custody':
        root.mkdir(exist_ok=False)
    need(root.is_dir() and not root.is_symlink() and not root.is_junction())
    prior,parent,budget.prior=read_history(root,stage,subject)
    need({p.name for p in root.iterdir()}==prior)
    started=pack(dict(stage=stage,subject=subject,parent=parent))
    seal(root/(stage+'.start'),started)
    budget.check(True)
    if stage=='custody':
        obs=projection.snapshot(database,rows,budget.check)
        words_ok(rows,obs)
        seal(root/'observations',pack(obs))
    else:
        obs=strict(regular(root/'observations').read_bytes())
        words_ok(rows,obs)
        data={}
        for scope in L.SCOPES:
            file=root/(scope+'.proof')
            if stage=='produce':
                indices=projection.selected(rows,scope)
                items=tuple((rows[i]['sheet'],t) for i in indices for t in obs[i])
                data[scope]=emit(file,items,budget.check)
            else:
                import audit_batch
                lines=[]
                for meta,sequence in zip(rows,obs,strict=True):
                    if meta['witness']!=scope[:2]:
                        continue
                    if len(scope)>2 and tuple(meta['stratum'])!=('1','A','H'):
                        continue
                    lines.append((meta['sheet'],tuple(sequence)))
                need([len(lines),sum(len(v) for h,v in lines),len(set(h for h,v in lines))]==shapes[scope][:3])
                data[scope]=audit_batch.audit(lines,readproof(file,budget.check))
            budget.check(True)
        if stage=='produce':
            seal(root/'producer',pack(data))
        else:
            need(pack(data)==regular(root/'producer').read_bytes())
            summary=pack(public(data,shapes))
            need(len(summary)<L.PUBLIC)
            seal(root/'aggregate',summary)
    need(rebind()==subject)
    need(read_history(root,stage,subject)[:2]==(prior,parent))
    need({p.name for p in root.iterdir()}==prior|set(FILES[stage])|{stage+'.start'})
    need(regular(root/(stage+'.start')).read_bytes()==started)
    hashes={f:filehash(regular(root/f)) for f in FILES[stage]}
    metrics=budget.check(True)
    need(metrics['bytes']+4096<L.STORAGE)
    end=pack(dict(stage=stage,subject=subject,parent=parent,start=sha(started),files=hashes,resources=metrics))
    seal(root/(stage+'.seal'),end)
    return dict(stage=stage,seal=sha(end),resources=metrics)
