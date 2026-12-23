"""Count states before measurement. No comparisons between words."""
import sys,json
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from itertools import accumulate
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as par
import sheet_pair_input as s
from sheet_pair_input import need
from same_word_capacity import pins
OUT=s.ROOT/'reports/repeat_allocation'
W=('IT','ZL')
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()+b'\n'
def write(name,x):
    buf=encode(x)
    with (OUT/name).open('xb') as f:f.write(buf)
    need(buf==(OUT/name).read_bytes())
    print(name,sha256(buf).hexdigest())
def check(name):
    for path,h in json.loads((OUT/name).read_bytes()).items():
        need(sha256((s.ROOT/path).read_bytes()).hexdigest()==h)
def quality(r,x):
    a,b=r['segments'],r['boundaries']
    rule,_=s.admission(r)
    if rule in ('locator','annotation','interruption','short'):return rule
    if not x.ok:return 'marker'
    if rule=='strict':return 'strict'
    if 'uncertain' in b and all(s.PLAIN.fullmatch(t) for t in a):
        want={'uncertain_space','not_plain_lowercase_eva'}
        if (set(r['flags'])==want and set(r['line_analysis_exclusions'])==want|{'fewer_than_3_strict_tokens'}
            and r['strict_tokens'] is None):return 'spacing'
    return 'other_quality'

def spec(r):
    stream=''.join(r['segments'])
    cuts=list(accumulate(map(len,r['segments'])))[:-1]
    return stream,{i for i,t in zip(cuts,r['boundaries'],strict=True) if t=='certain'},set(cuts)
def plan(a,b):
    reads=(spec(a),spec(b))
    (x,u,U),(y,v,V)=reads
    whole=[(x,u&v,U|V)] if x==y else list(reads)
    return dict(same=x==y,minimum=1+min(len(f) for _,f,_ in whole),
        distinct_cuts=None if x!=y else len(U^V),
        options=[len(c-f) for _,f,c in whole],
        sizes=[sum(1<<len(c-f) for _,f,c in t) for t in (whole,[reads[0]],[reads[1]])],
        ordinals=[sorted(U),sorted(V)],doubt=[sorted(U-u),sorted(V-v)])
def index(raw):
    rows,_=par.project(raw)
    ix=defaultdict(dict)
    for (r,h,_),x in zip(raw,rows,strict=True):
        need(x.view in W and x.key not in ix[x.view] and x.sheet==h)
        ix[x.view][x.key]=(r,x,quality(r,x))
    for w in W:
        pages=defaultdict(list)
        for p,n in ix[w]:
            pages[p].append((ix[w][p,n][1].serial,n))
        for t in pages.values():
            u=sorted(t)
            need(all(i<j and m<n for (i,m),(j,n) in zip(u,u[1:])))
    return ix
def admit(raw):
    ix=index(raw)
    rows={}
    joins={}
    chains=[]
    info=defaultdict(Counter)
    def add(t,values):
        for level in ('all','split/'+t['label'],'sheet/'+t['sheet'],'quire/'+t['sheet'].split('-')[0]):
            info[level].update(values)
    for p,n in sorted(set(ix['IT'])|set(ix['ZL'])):
        z=[ix[w].get((p,n)) for w in W]
        r,x,_=z[0] or z[1]
        k=r['locus_id']
        q=[a[2] if a else 'missing' for a in z]
        t=dict(sheet=x.sheet,label=x.label,address=k,quality=q,
               slots=[a[1].n if a else None for a in z],
               source=[(a[0]['source_line_start'],a[0]['source_line_end']) if a else None for a in z])
        if not all(z):reason='missing'
        elif any((a[0]['locus_id'],a[0]['locus_type'],a[1].sheet,a[1].label)!=
                 (k,r['locus_type'],x.sheet,x.label) for a in z):reason='mapping'
        elif not set(q)<={'strict','spacing'}:reason='quality'
        else:
            t.update(plan(z[0][0],z[1][0]))
            reason='eligible' if t['minimum']>=4 else 'short_realization'
        t['reason']=reason
        rows[p,n]=t
        add(t,Counter(['rows','row_'+reason,'IT_'+q[0],'ZL_'+q[1]]))
    for (p,n),t in rows.items():
        k=t['address']
        right=p,n+1
        if right not in rows:reasons=['missing_next']*2
        else:
            reasons=[par.status(ix[w][p,n][1],ix[w][right][1]) if
                     (p,n) in ix[w] and right in ix[w] else 'missing' for w in W]
        joins[k]=reasons
        if reasons!=['inside']*2 or any(rows[y]['reason']!='eligible' for y in ((p,n),right)):
            continue
        u=rows[right]
        need(t['sheet']==u['sheet'] and t['label']==u['label'])
        if not chains or chains[-1][-1]!=k:chains.append([k])
        chains[-1].append(u['address'])
        add(t,dict(links=1,identical_links=int(t['same'] and u['same']),
                   variable=int(any(any(i['options']) for i in (t,u))),
                   variable_common=int(any(i['same'] and any(i['options']) for i in (t,u))),
                   states=t['sizes'][0]*u['sizes'][0],IT_states=t['sizes'][1]*u['sizes'][1],
                   ZL_states=t['sizes'][2]*u['sizes'][2]))
    table={v['address']:v for v in rows.values()}
    need(len(rows)==len(table))
    for chain in chains:
        add(table[chain[0]],{'runs':1})
        for k in chain:
            t=table[k]
            add(t,dict(linked_lines=1,identical_lines=int(t['same']),variable_lines=int(any(t['options'])),
                 versions=t['sizes'][0],IT_versions=t['sizes'][1],ZL_versions=t['sizes'][2],
                 distinct_spacing=int(bool(t['distinct_cuts'])),IT_doubt=len(t['doubt'][0]),ZL_doubt=len(t['doubt'][1])))
    total=info['all']
    for tag in ('sheet','quire'):
        total[tag+'s']=sum(1 for l,v in info.items() if l.startswith(tag+'/') and v['links'])
    total['max_product']=max((table[i]['sizes'][0]*table[j]['sizes'][0]
                       for chain in chains for i,j in zip(chain,chain[1:])),default=0)
    ok=all(total[g]>=n for g,n in zip(('links','sheets','quires','variable'),(200,15,4,50)))
    return dict(rows=table,joins=joins,chains=chains,summary=info,passed=ok)
def load():
    pins()
    check('admission.json')
    return par.src.read()
def test():
    import copy
    def row(w,n):
        return (dict(raw_text='aa.bb.cc.dd',locator='+',source_id=w,page='p',locus_id='p.'+str(n),
            locus_number=n,locus_type='P0',invalid_locus=False,transcriber='t',effective_variables={},
            inline_annotations=[],paragraph_start=False,paragraph_end=False,split='train',source_line_start=n,
            source_line_end=n,_serial=n,flags=[],line_analysis_exclusions=[],line_analysis_eligible=True,
            segments=['aa','bb','cc','dd'],strict_tokens=['aa','bb','cc','dd'],boundaries=['certain']*3),'q1-1','1')
    z=[row(w,n) for w in W for n in range(1,4)]
    need(admit(z)['chains']==[['p.1','p.2','p.3']])
    for i in [1,4]:need(not admit(z[:i]+z[i+1:])['chains'])
    for change in [dict(locus_type='P1'),dict(locator='='),dict(invalid_locus=True),
        dict(raw_text='aa.<*>bb.cc.dd',inline_annotations=['*']),dict(_serial=1),
        dict(line_analysis_exclusions=['linked_fragment'],line_analysis_eligible=False)]:
        y=copy.deepcopy(z)
        y[4][0].update(change)
        if '_serial' in change:continue
        need(not admit(y)['chains'])
    for change in (z+[z[0]],z+[row('IT',2)]):
        try:admit(change)
        except ValueError:pass
        else:raise AssertionError
    y=copy.deepcopy(z)
    y[4][0]['_serial']=1
    try:admit(y)
    except ValueError:pass
    else:raise AssertionError
    y=copy.deepcopy(z)
    for i in (4,5):y[i][0]['_serial']+=1
    need(admit(y)['chains']==[['p.2','p.3']])
    y=copy.deepcopy(z)
    y[4][0].update(raw_text='<%>aa.bb.cc.dd',paragraph_start=True,inline_annotations=['%'])
    need(admit(y)['chains']==[['p.2','p.3']])
    a=y[4][0]
    a.update(segments=['a','a','bb','cc','dd'],boundaries=['uncertain']+['certain']*3,
             flags=['uncertain_space','not_plain_lowercase_eva'],line_analysis_eligible=False,
             line_analysis_exclusions=['uncertain_space','not_plain_lowercase_eva','fewer_than_3_strict_tokens'],
             strict_tokens=None,raw_text='a,a.bb.cc.dd',paragraph_start=False,inline_annotations=[])
    t=admit(y)['rows']['p.2']
    need(t['reason']=='eligible' and t['sizes']==[2,1,2])
    a['segments'][0]='x'
    need(admit(y)['rows']['p.2']['sizes']==[3,1,2])
    a['segments'][0]='?'
    need(not admit(y)['chains'])
    a['segments'][0]='a'
    a['boundaries'][1]='uncertain'
    need(admit(y)['rows']['p.2']['reason']=='short_realization')
    a['flags'].append('illegible')
    need(not admit(y)['chains'])
    print('PASS gaps, lost records, roles, aliases, flags, streams, minima and optional cuts')
if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__)
    if sys.argv[1:]==['test']:test()
    else:
        need(sys.argv[1:]==['count'])
        t=admit(load())
        write('counts.json',t)
        print(t['passed'],t['summary']['all'])
