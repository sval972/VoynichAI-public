"""AM 302 only. Reproduce existing run selection and bind it to source elements."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import chain
from pathlib import Path
from types import FunctionType
import historical_lineation as h

old=h.old
tag=old.tag
LEVELS=('facs','dipl')


def structure(root,level,index):
    # Preorder identifiers refer to the entire common XML tree, independent of layer.
    events=[]
    slots={}
    def walk(x,parent=None):
        kind=tag(x)
        if kind in old.LAYERS and kind!=level:
            return
        if kind=='w':
            assert parent is None
            parent=index[x]
            slots[parent]=len(events)
        if kind in ('pb','cb','lb') and x.get('ed')=='ms':
            events.append((kind,x.get('n'),parent,index[x]))
        for y in x:
            walk(y,parent)
    walk(root)
    return events,slots


def physical(structs):
    (a,sa),(b,sb)=structs
    assert len(a)==len(b)
    counts=Counter()
    labels={}
    lines=set()
    for j,(x,y) in enumerate(zip(a,b)):
        kind,n,parent,i=x
        assert x[:3]==y[:3]
        if i!=y[-1]:
            # Replicated events must lie inside the same XML word at the same
            # offset in its ordered sequence of physical milestones.
            assert parent is not None and sa[parent]==sb[parent]
            counts['replicated_'+kind]+=1
        if kind=='pb':
            assert n and n not in labels  # the old extractor keys on these
            labels[n]=j
            lines.clear()
        if kind=='lb':
            counts['repeated_line_label']+=int(n in lines)
            lines.add(n)
    counts['page_events']=len(labels)
    return labels,dict(counts)


def align(root,levels=LEVELS):
    nodes=list(root.iter())
    index={x:i for i,x in enumerate(nodes)}
    assert len(index)==len(nodes)
    structs=[structure(root,u,index) for u in levels]
    labels,counts=physical(structs)
    extracts=[]
    for u,(events,slots) in zip(levels,structs):
        # Reuse exactly the old extractor, with an ordinal attached at source.
        def named(w,level):
            s=old.surface(w,level)
            return (index[w],s) if s else None
        tagged=FunctionType(old.law.__code__,dict(old.law.__globals__,surface=named))
        rows,summary=tagged(root,u)
        plain,z=old.law(root,u)
        assert z==summary and plain=={p:[[[x for i,x in row] for row in run] for run in runs]
                                      for p,runs in rows.items()}
        by_interval=defaultdict(list)
        for i,j in slots.items():
            by_interval[j].append(i)
        page_at={}
        page=None
        for j,e in enumerate(events):
            if e[0]=='pb':
                page=j
            page_at[j]=page
        keys={}
        visited=set()
        for label,runs in rows.items():
            p=labels[label]
            for run in runs:
                prev=None
                for row in run:
                    ids=tuple(v[0] for v in row)
                    end=slots[ids[0]]
                    assert end>0 and end<len(events) and ids==tuple(by_interval[end])
                    assert prev is None or prev==end-1
                    prev=end
                    l,r=events[end-1:end+1]
                    assert l[0]==r[0]=='lb' and l[2]==r[2]==None and int(r[1])==int(l[1])+1
                    assert p==page_at[end] and not visited.intersection(ids)
                    visited.update(ids)
                    key=(p,l[3],r[3])
                    assert key not in keys
                    keys[key]=ids
        extracts.append((plain,rows,z,keys))
    return nodes,labels,counts,extracts


def selected(records,labels,u):
    plain,rows,z,keys=records
    base=h.EXPECTED[u]
    assert [z.get(k,0) for k in ('lb','lb_inside_word','pb','cb','paragraphs','complete_lines')]==[5011,1085,174,0,2,2374]
    assert len(keys)==2374
    # Confirm unmodified historical selection, without accessing old outputs.
    audit=old.compare(plain)
    assert [audit[t] for t in ('paired_documents','paired_words','runs','widths')]==list(base[:4])
    assert [audit['arms'][k]['windows'] for k in h.ARMS]==base[4]
    assert all(abs(a*10000-b)<=.50000001 for a,b in zip(
        chain.from_iterable(audit['arms'][k]['margins'] for k in h.ARMS),base[5],strict=True))
    widths=base[3]
    reverse={v:k for k,v in keys.items()}
    assert len(keys)==len(reverse)
    pick={}
    units=[]
    pp=[]
    for label,runs in rows.items():
        unit=[]
        for run in runs:
            seq,arms=h.layouts([[s for _,s in line] for line in run],widths)
            if min(map(len,arms))<4:
                continue
            unit.append((seq,arms))
            for row in run:
                key=reverse[tuple(i for i,x in row)]
                assert key[0]==labels[label] and key not in pick
                pick[key]=tuple(row)
        if unit:
            units.append(unit)
            pp.append(labels[label])
    assert len(units)==base[0] and sum(map(len,pick.values()))==base[1] and len(pick)==1196
    return pick,units,pp


def common(x,y):
    pairs=defaultdict(list)
    seen=set()
    for k in sorted(x.keys() & y.keys()):
        left,right=x[k],y[k]
        assert tuple(i for i,v in left)==tuple(i for i,v in right)
        assert not seen.intersection(i for i,v in left)
        seen.update(i for i,v in left)
        pairs[k[0]].append(tuple((a,b) for (_,a),(_,b) in zip(left,right)))
    return dict(pairs),seen


def load():
    assert Path.cwd().resolve()==h.ROOT
    for mod,pin in [(h,'1f2ce7c2502da5d027a8d87aee5ca4be2e119b53e86cbe3d7065b05b33af2ec0'),
                    (old,'e913a5c383d55a5859abfb3aa075faa29e19039c533331d37dfbbdb157fc2611')]:
        assert sha256(Path(mod.__file__).read_bytes()).hexdigest()==pin
    assert sha256(h.DECLARATIONS.read_bytes()).hexdigest()==h.TABLE_SHA=='12e56c0474517d1bd650902fbb145671b743e02f39c30958311784a8ceabbf78'
    assert h.PINS['AM-302-fol']=='db6482895891b85e086451c52dea48dd1f1dad208ecfa37a4229e039fa50d718'
    nodes,labels,meta,records=align(old.body('AM-302-fol'))
    panels=[selected(r,labels,u) for r,u in zip(records,LEVELS)]
    x,y=[a[0] for a in panels]
    pages,ids=common(x,y)
    meta.update(shared_pages=len(pages),shared_lines=len(x.keys()&y.keys()),shared_tokens=len(ids),
                only_lines=[len(x.keys()-y.keys()),len(y.keys()-x.keys())],
                only_tokens=[sum(len(t) for k,t in a.items() if k not in b) for a,b in ((x,y),(y,x))],
                bounded_common=len(records[0][-1].keys() & records[1][-1].keys()))
    # Incidence of explicit editorial tags only. No reconstruction of individual targets.
    support=Counter()
    for i in ids:
        w=nodes[i]
        def marks(u):
            layer,=[v for v in w.iter() if tag(v)==u]
            return {tag(q) for q in layer.iter()}
        f,d=marks('facs'),marks('dipl')
        support['facs_am']+='am' in f
        support['dipl_am']+='am' in d
        support['dipl_ex']+='ex' in d
        support['paired_markup']+=('am' in f and 'ex' in d)
        if old.surface(w,'facs')!=old.surface(w,'dipl'):
            support['different']+=1
            support['different_no_am_or_ex']+=not (f|d)&{'am','ex'}
    meta['markup']=dict(support)
    return panels,pages,meta
