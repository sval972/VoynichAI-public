"""Outcome-free denominators for common opportunities, using the admission record alone."""
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path
import sys,csv,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from passage_frame import P,pin,need,W

def links(rows):
    sizes=Counter(rows.values())
    result={k:v*(len(rows)-v) for k,v in sizes.items()}
    y=Counter()
    for a,b in combinations(rows.values(),2):
        if a!=b:
            y[a]+=1
            y[b]+=1
    need(all(y[k]==v for k,v in result.items()) and sum(y.values())==sum(result.values()))
    return Counter(result)
def coverage():
    pin('freeze.json')
    a,b=(json.loads((P/'support.json').read_bytes())[w]['rows'] for w in W)
    fields=['raw','eligibleIT','eligibleZL','bothAddress','bothKind']
    sel={j:{} for j in fields}
    data=defaultdict(Counter)
    for k in sorted(a.keys()|b.keys()):
        t=a.get(k,b.get(k))
        q=t['q']
        pair=[a.get(k),b.get(k)]
        z=Counter(raw=1,ambiguous=0)
        sel['raw'][k]=q
        for w,r in zip(W,pair):
            if r is None:z[w+'missing']+=1;continue
            need(all(t[f]==r[f] for f in ['page','split','group','sheet','q']))
            z[w+'_'+r['status']]+=1
            if r['nonliteral']:z[w+'_nonliteral']+=1
            for flag in r['flags']:z[w+'_flag_'+flag]+=1
            if r['status'] in ('spacing','strict'):
                sel['eligible'+w][k]=q
                z['eligible'+w]+=1
        same=all(pair) and a[k]['kind']==b[k]['kind']
        if all(pair) and not same:z['differentKind']+=1
        if z['eligibleIT'] and z['eligibleZL']:
            sel['bothAddress'][k]=q
            z['bothAddress']+=1
            if same:
                z['bothKind']+=1
                sel['bothKind'][k]=q
        for s in ('all',q,t['page']):data[s].update(z)
    columns=sorted(set().union(*data.values()))
    with (P/'losses.csv').open('w',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['level',*columns])
        for k,z in sorted(data.items()):wr.writerow([k,*[z[j] for j in columns]])
    pairs={k:links(t) for k,t in sel.items()}
    with (P/'opportunities.csv').open('w',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['gathering',*fields,'union','shared_lower','shared_upper'])
        for q in ['all',*sorted(pairs['raw'],key=lambda x:int(x[1:]))]:
            row=[sum(pairs[x].values())//2 if q=='all' else pairs[x][q] for x in fields]
            r,i,z,both,same=row
            union=i+z-both
            wr.writerow([q,*row,union,same/union if union else '',both/union if union else ''])
            if q=='all':print('pairs',row,union)
    print(data['all'])
    # One spelling repeated on two sides, other sides distinct. Lose one copy
    # versus a distinct row, with equal recorded sample sizes.
    toy=['a'*15,'a'*15,'b'*15,'c'*15]
    def shared(ids):return sum(any(toy[i]==toy[j] for j in ids if i!=j) for i in ids)
    need(shared([0,1,2])==2 and shared([0,2,3])==0)
if __name__=='__main__':coverage()
