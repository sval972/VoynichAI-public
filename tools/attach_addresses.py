"""No spelling input. Audit ordinal joins without closing gaps."""
import sys,json
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import line_attachment as c
from hashlib import sha256
need=c.need

def key(x):
    side,i=x['address'].rsplit('.',1)
    need(side==x['side'] and i.isascii() and i.isdecimal())
    return (side,int(i))
def compare(left,right):
    """Keep every distinct numbered locator. Never automatically resolve a collision."""
    idx=[]
    bad=defaultdict(set)
    for records in (left,right):
        groups=defaultdict(list)
        sides=defaultdict(list)
        for x in records:
            groups[key(x)].append(x)
            sides[x['side']].append(x)
        for k,rows in groups.items():
            if len(rows)!=1:bad[k].add('repeat')
        for rows in sides.values():
            for i in rows:
                a,b=i['source_lines']
                if a>b:bad[key(i)].add('interval')
            for x,y in combinations(sorted(rows,key=key),2):
                if x['source_lines'][1]>=y['source_lines'][0]:
                    for i in (x,y):bad[key(i)].add('order')
        idx.append(groups)
    both=idx[0].keys() & idx[1].keys()
    for k in both:
        a,b=[j[k][0] for j in idx]
        for field in ('address','kind','sheet','group','fold','split'):
            if a[field]!=b[field]:bad[k].add(field)
    return idx,bad
def tiny():
    def records(nums):
        return [dict(address='s.'+str(n),side='s',sheet='q',group='g',fold=3,split='train',kind='P0',
                     source_lines=[j,j]) for j,n in enumerate(nums)]
    l=records([1,2,4])
    for r,common,ambig in (([1,4],{1,4},set()),([1,2,3,4],{1,2,4},set()),
                           ([1,2,2,4],{1,2,4},{2}),([1,4,2],{1,2,4},{2,4})):
        (a,b),bad=compare(l,records(r))
        need({i for _,i in a.keys()&b.keys()}==common and {i for _,i in bad}==ambig)
    for field,value in [('kind','P1'),('source_lines',[0,1]),('address','s.02'),('group','other')]:
        r=records([1,2,4])
        r[1][field]=value
        need(('s',2) in compare(l,r)[1])
    print('PASS omission, insertion, duplicate, inversion, interval, kind, numeric alias and mapping conflict')

def audit():
    for name in ('selection','simulation'):
        for f,s in json.loads((c.OUT/(name+'.json')).read_bytes()).items():
            need(sha256((c.ROOT/f).read_bytes()).hexdigest()==s)
    _,r=c.verify_layout()
    elig=json.loads((c.OUT/'eligibility.json').read_bytes())
    data=json.loads((c.OUT/'support.json').read_bytes())
    vs=('IT','ZL')
    idx,bad=compare(*[[v for (u,k),v in r.items() if u==w] for w in vs])
    # Upstream rejects duplicate literal IDs. Abort if a numeric collision escaped.
    need(all(len(t)==1 for a in idx for t in a.values()))
    offered={}
    for w in vs:
        need(set(elig[w])=={k for (z,k),v in r.items() if z==w and v['rule']=='strict'})
        for k,t in elig[w].items():
            x=r[w,k]
            opts=set(map(tuple,t['offers']))
            need(len(opts)==len(t['offers']) and all(2<=b<=d-2 and d<=x['slots'] for b,d in opts))
            pick=min(opts,key=lambda v:(sha256(json.dumps(['same-line-20261221-v1',x['side'],k,*v],
                         separators=(',',':')).encode()).hexdigest(),v),default=None)
            need(t['selected']==(list(pick) if pick else None))
            offered[w,k]=(opts,pick)
    table=defaultdict(Counter)
    for k in sorted(idx[0].keys()|idx[1].keys()):
        xy=[a[k][0] if k in a else None for a in idx]
        x=xy[0] or xy[1]
        strict=[bool(t and t['rule']=='strict') for t in xy]
        offers=[offered.get((w,t['address']),(set(),None)) if t else (set(),None) for w,t in zip(vs,xy)]
        picked=[b is not None for _,b in offers]
        z=Counter(union=1)
        good=k not in bad
        if not good:
            z['ambiguous']+=1
            for reason in bad[k]:z['flag_'+reason]+=1
        if all(xy):z['both_rows']+=1
        for i,w in enumerate(vs):
            t=xy[i]
            if not t:continue
            if not xy[1-i]:z[w+'_alone']+=1
            u=xy[1-i]
            reason=('absent' if not u else u['rule'] if not strict[1-i] else 'no_offer')
            if strict[i]:
                z[w+'_strict']+=1
                z[w+'_offers']+=len(offers[i][0])
                cat=('ambiguous' if not good else 'absent' if u is None else 'no_window' if not strict[1-i]
                     else 'unequal' if u['slots']!=t['slots'] else 'shared')
                z[w+'_links_'+cat]+=t['slots']-1
                if not strict[1-i]:z[w+'_strict_only_'+reason]+=1
            if picked[i]:
                z[w+'_picked']+=1
                if not picked[1-i]:z[w+'_picked_only_'+reason]+=1
        if all(strict):
            equal=xy[0]['slots']==xy[1]['slots']
            band='equal' if equal else 'unequal'
            a,b=offers
            for prefix in (['upper','lower'] if good else ['upper']):
                z[prefix+'_strict_'+band]+=1
                if all(picked):z[prefix+'_picked_'+band]+=1
                if equal:
                    common=len(a[0]&b[0])
                    z[prefix+'_ordinal_links']+=xy[0]['slots']-1
                    z[prefix+'_common_offers']+=common
                    z[prefix+'_common_offer_rows']+=int(common>0)
                    z[prefix+'_same_pick']+=int(a[1] is not None and a[1]==b[1])
        for name in ('all','sheet/'+x['sheet'],'split/'+x['split'],'joint/'+x['sheet']+'/'+x['split']):
            table[name].update(z)
    for w in vs:
        for name,z in table.items():
            if name.startswith('joint/'):continue
            v=data[w]['support'].get(name,{})
            for a,b in [('strict','rule_strict'),('picked','selected'),('offers','offers')]:
                need(z[w+'_'+a]==v.get(b,0))
            need(sum(n for k,n in z.items() if k.startswith(w+'_links_'))==v.get('links',0))
    print('ambiguities',len(bad))
    z=table['all']
    for k,n in [('strict_equal',954),('strict_unequal',136),('ordinal_links',6608)]:
        need(z['lower_'+k]<=n<=z['upper_'+k])
    print(z)
    for k in ('split/train','split/validation'):print(k,table[k])
    path=c.OUT/'addresses.json'
    if path.exists():need(path.read_bytes()==c.encode(table)+b'\n')
    else:print(c.save(path,table))
if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.no_site and __debug__ and sys.dont_write_bytecode)
    tiny()
    if sys.argv[1:]==['audit']:audit()
    else:need(sys.argv[1:]==['test'])
