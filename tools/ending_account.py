"""Read-only opportunity and gain reconciliation on saved receipts."""
import sys,gzip,json,random,itertools,math
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_frame as f
from ending_check import close

def coverage(data,grades,desc,res):
    frame=desc['frame']
    positions=frame['positions']
    freq=Counter(p[3] for p in positions)
    parts=defaultdict(Counter)
    top=Counter()
    exposure=defaultdict(set)
    for p,e in zip(positions,grades,strict=True):
        key=p[-1]
        count=freq[p[3]]
        d=data[key]
        role='none' if not d['D'] else 'hit' if any(e in a for k,a in d['D']) else 'miss'
        cell=parts[role]
        weight=1/len(freq)/count
        cell['tokens']+=1
        cell['weight']+=weight
        exposure[p[3]].add((key,e))
        for k in 'pF':cell[k]+=weight*math.log2(d['q'][e]/d[k][e])
        for k in 'Fpq':
            best=max(d[k])
            top[k]+=sum(best-x<=1e-12 for x in d[k])>1
        if role=='miss':
            close(2*d['q'][e],d['F'][e])
            close(2*d['p'][e],d['F'][e])
    assert {k:len(a) for k,a in exposure.items()}==frame['unique_sheet']
    close(sum(z['p'] for z in parts.values()),res['screen']['gain'])
    close(sum(z['F'] for z in parts.values()),res['screen']['vsF'])
    close(-parts['miss']['weight'],parts['miss']['F'])
    assert all(not parts[role]['p'] for role in ('miss','none'))
    top_sheet=max(res['sheets'],key=res['sheets'].get)
    close((sum(res['sheets'].values())-res['sheets'][top_sheet])/(len(freq)-1),res['screen']['worst'])
    return dict(coverage=parts,top_ties=top,largest_sheet_gain=res['sheets'][top_sheet],
                largest_gain_n=freq[top_sheet],unique_per_sheet=sum(map(len,exposure.values())),
                tv_max=max(r['tv'] for r in data),S_max=max(len(r['S']) for r in data))

def check_draws(w,d,p,s):
    # Reconstruct answer variates separately using subtraction and saved key order.
    rows=defaultdict(list)
    for pos in p:rows[pos[-1]].append(pos[3])
    for law in 'pq':
        for mode in ('single','shared'):
            rec=s['summary'][law+'_'+mode]
            for j,a in enumerate(rec['draws']):
                rng=random.Random(f'ends/sim/{w}/{law}/{mode}/{j}')
                gains=defaultdict(list)
                vs=defaultdict(list)
                for i,t in enumerate(d):
                    for k,h in enumerate(rows[i]):
                        if k==0 or mode=='single':
                            v=rng.random()
                            for e,pr in enumerate(t[law]):
                                v-=pr
                                if v<0:break
                        gains[h].append(math.log2(t['q'][e])-math.log2(t['p'][e]))
                        vs[h].append(math.log2(t['q'][e])-math.log2(t['F'][e]))
                values=[sum(g)/len(g) for g in gains.values()]
                close(sum(values)/len(values),a['gain'])
                close((sum(values)-max(values))/(len(values)-1),a['worst'])
                close(sum(sum(b)/len(b) for b in vs.values())/len(vs),a['vsF'])
    print(w,'400 gain, fallback and omission reconstructions passed')

def condition():
    for n in range(1,20):
        for j in range(1,n):
            f=j/n
            r=(2*f/(1+f), (1-f)/(1+f))
            for a,b in itertools.product([.02,.2,.4,.95],repeat=2):
                # Keep portions a,b of two disjoint supports, then renormalize.
                p=f*a/(f*a+(1-f)*b)
                q=r[0]*a/(r[0]*a+r[1]*b)
                assert abs(p-q)<=3-2*math.sqrt(2)+1e-12
                close(q,2*p/(1+p))
    # A mixture with unconditional chance .2 on removed outcomes vs .5.
    P=[.2,.3,.5];Q=[.5,.2,.3]
    for e in [1,2]:
        close(math.log2((Q[e]/sum(Q[1:]))/(P[e]/sum(P[1:]))),
              math.log2(Q[e]/P[e])+math.log2(sum(P[1:])/sum(Q[1:])))

if __name__=='__main__':
    assert __debug__
    condition()
    f.verify('method.json')
    seal=f.read('audit.json')
    for k in ('answers','result'):assert seal[k]==f.sha((f.OUT/(k+'.json')).read_bytes())
    for w in f.VIEWS:
        raw=(f.OUT/(w+'.gz')).read_bytes()
        assert f.sha(raw)==f.read('forecasts.json')[w]
        d=json.loads(gzip.decompress(raw))
        doc=f.read('support.json')[w]
        print(w,coverage(d,f.read('answers.json')[w],doc,f.read('result.json')[w]))
        s=f.read('sim_'+w+'.json')
        assert f.sha(f.encode(s))==f.read('sensitivity.json')[w]
        check_draws(w,d,doc['frame']['positions'],s)
