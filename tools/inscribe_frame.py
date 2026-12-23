"""Fold-specific eligibility. No probabilities or grade comparisons."""
import sys,json,hashlib,math
from collections import Counter,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import inscribe_reader as reader,sheet_pair_layouts as layout,sheet_pair_coverage as coverage
from same_word_capacity import pins
from sheet_pair_input import need,ROOT
OUT=ROOT/'reports/inscription_transfer'
VIEWS=('IT','ZL')
def encode(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(p,x):
    raw=encode(x)
    with (OUT/p).open('xb') as f:f.write(raw)
    need((OUT/p).read_bytes()==raw)
def verify(p):
    for k,v in json.loads((OUT/p).read_bytes()).items():
        need(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v)

def dictionary(rows,folds,sections):
    labels={w:[] for w in VIEWS}
    public={w:[] for w in VIEWS}
    counts={w:defaultdict(Counter) for w in VIEWS}
    for r,h,hand in rows:
        w=r['source_id']
        t=r['locus_type']
        a=r['locus_id']
        base=dict(page=r['page'],group=r['folio_group'],split=r['split'],sheet=h,fold=folds[h],loc=a,
                  subtype=t,section=sections[r['page']],hand=hand)
        if t not in reader.ROLES:record=dict(base,rule='extraneous' if t=='Lx' else 'unknown')
        else:
            rule=reader.eligibility(r)
            record=dict(base,rule=rule,flags=r['line_analysis_exclusions'],locator=r['locator'],
                        lines=[r['source_line_start'],r['source_line_end']])
            if rule=='admitted':
                x=r['segments'][0]
                labels[w].append((h,folds[h],x,t))
                for k in ('all','sheet/'+h,'type/'+t,'split/'+r['split']):counts[w][k][x]+=1
        public[w].append(record)
    stats={}
    for w,d in counts.items():
        stats[w]={k:dict(records=sum(c.values()),types=len(c),one=sum(v==1 for v in c.values()),
                         repeated=sum(v>=2 for v in c.values())) for k,c in d.items()}
    return labels,public,stats

def prose(lines,collect=False):
    bag={w:defaultdict(Counter) for w in VIEWS}
    offers={w:[] for w in VIEWS}
    exposure={w:[] for w in VIEWS}
    grades={w:[] for w in VIEWS}
    for r in lines:
        z=r.slots
        bag[r.w][r.fold,r.sheet].update(t for t in z[1:-1] if t)
        for i in range(1,len(z)-2,2):
            a,b=z[i:i+2]
            if not a or not b or min(len(a),len(b))<2 or len(a)+len(b)<5:continue
            offers[r.w].append((r.fold,r.sheet,a+b))
            exposure[r.w].append([r.loc,r.kind,i,r.sheet,r.fold,r.split])
            if collect:grades[r.w].append(len(a)-2)
    return bag,offers,exposure,grades
def choices(s):return [(s[:i],s[i:]) for i in range(2,len(s)-1)]
def cell(x,c):
    return len(x),x[0],x[-1],c[x].bit_length()-1
def fit(bag,offers,labels,f):
    stems=Counter()
    sheets=set()
    for (k,h),d in bag.items():
        if k!=f:stems.update(d);sheets.add(h)
    src=defaultdict(set)
    for h,k,x,t in labels:
        if k!=f:src[x].add(h);sheets.add(h)
    q=[(i,h,s) for i,(k,h,s) in enumerate(offers) if k==f]
    need(not sheets.intersection(h for i,h,s in q))
    pool=defaultdict(set)
    qs=[]
    for i,h,s in q:
        opts=choices(s)
        need(len(opts)==len(s)-3>=2)
        for e in opts:
            for x in e:pool[cell(x,stems)].add(x)
        qs.append((i,h,opts))
    return stems,dict(src),qs,{c:sorted(v) for c,v in sorted(pool.items())}
def boost(opts,listed):return tuple(int(a in listed)+int(b in listed) for a,b in opts)
def capacity(bag,offers,labels):
    changed=set();changed_types=set();movable=set();both=set();used=set();suppliers=set()
    byfold=[]
    for f in range(5):
        stems,src,q,pool=fit(bag,offers,labels,f)
        free={x for v in pool.values() if any(t not in src for t in v) for x in v if x in src}
        cells={x for v in pool.values() if any(t in src for t in v) and any(t not in src for t in v) for x in v}
        movable.update(free)
        subset=[(i,h,e) for i,h,e in q if len(set(boost(e,src)))>1]
        changed.update(i for i,h,e in subset)
        words={x for i,h,e in subset for a in e for x in a if x in src}
        changed_types.update(words)
        both.update(words&free)
        for x in words:used.update(src[x])
        for v in src.values():suppliers.update(v)
        byfold.append(dict(n=len(q),changed=len(subset),target_sheets=len({h for i,h,e in subset}),
                      offered_types=sum(map(len,pool.values())),movable=len(cells),free_listed=len(free),
                      in_changes=len(words),in_both=len(words&free),source_sheets=len(set().union(*src.values()))))
    h=Counter(offers[i][1] for i in changed)
    return dict(n=len(offers),changed=len(changed),per_sheet=h,types=len(changed_types),movable_listed=len(movable),
                eligible_sheets=len(h),sources=len(suppliers),contributing=len(used),intersection=len(both),folds=byfold,
                ok=len(changed)>=100 and len(h)>=12 and len(changed_types)>=20 and len(suppliers)>=5 and len(movable)>=10)
def intake(collect=False):
    pins()
    verify('admission.json')
    grants,d=reader.scope()
    need(len(d)==169 and Counter(grants.values())==Counter(train=47,validation=27))
    fold=coverage.folds(d)
    info=layout.read('coverage',layout.PIN)
    ro=layout.read('roster',info['roster'])
    need(ro['folds']==fold and {p:tuple(x) for p,x in ro['design'].items()}==d)
    design,l=reader.read()
    need(d==design)
    labels,lex,stats=dictionary(l,fold,layout.sections())
    design,p=coverage.source.read()
    need(d==design)
    need(not {(r['source_id'],r['locus_id']) for r,h,j in l}.intersection((r['source_id'],r['locus_id']) for r,h,j in p))
    lines,x=coverage.project(p,fold)
    need(x==layout.read('exposure',info['exposure']))
    bag,offers,exposure,answers=prose(lines,collect)
    result=dict(labels=lex,stats=stats,positions=exposure,capacity={w:capacity(bag[w],offers[w],labels[w]) for w in VIEWS})
    return result,{w:(bag[w],offers[w],labels[w]) for w in VIEWS},answers
if __name__=='__main__':
    need(sys.argv[1:]==['count'] and __debug__ and sys.flags.isolated and sys.flags.no_site)
    q,_,_=intake()
    write('support.json',q)
    for w in VIEWS:
        print(w,{k:v for k,v in q['capacity'][w].items() if k not in ('per_sheet','folds')})
        print(q['stats'][w].get('all'),Counter(x['rule'] for x in q['labels'][w]))
