"""Reproducible exploratory development support. Does not fit or score a model."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_input as source
from collections import Counter,defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json

OUT=source.ROOT/'reports/sheet_pair_coverage'
need=source.need


def folds(design):
    # Stratify reflected sheets by original split composition only.
    labels=defaultdict(set)
    owner={}
    for g,s,h,_ in design.values():
        need(owner.setdefault(g,h)==h)
        labels[h].add(s)
    order=sorted(labels,key=lambda h:(sorted(labels[h]),sha256(('pair-sheet-v1/'+h).encode()).digest()))
    return {h:i%5 for i,h in enumerate(order)}


@dataclass(frozen=True)
class Line:
    w:str
    page:str
    group:str
    split:str
    sheet:str
    fold:int
    hand:str
    section:str
    variety:str
    order:int
    loc:str
    kind:str
    rule:str
    slots:tuple

    def ids(self,arm):
        if arm=='strict' and self.rule!='strict':
            return []
        return [i for i,x in enumerate(self.slots) if x is not None]

    def key(self):
        return self.loc,self.kind

    def pairs(self,arm):
        return source.edges(self.ids(arm))


def project(rows,allocation):
    lines=[]
    exposure=[]
    for r,h,hand in rows:
        w=r['source_id']
        rule,ids=source.admission(r)
        v=r['page_variables']
        x=Line(w,r['page'],r['folio_group'],r['split'],h,allocation[h],hand,
               v.get('I'),v.get('L'),r['source_line_start'],r['locus_id'],r['locus_type'],rule,
               tuple(t if i in ids else None for i,t in enumerate(r['segments'])))
        lines.append(x)
        exposure.append(dict(w=w,side=x.page,group=x.group,split=x.split,sheet=h,fold=x.fold,
            address=x.loc,kind=x.kind,source_lines=[x.order,r['source_line_end']],rule=rule,
            flags=r['line_analysis_exclusions'],eligible=r['line_analysis_eligible'],
            uncertain=[i for i,t in enumerate(r['boundaries']) if t!='certain'],
            slots=len(x.slots),usable=ids))
    lines.sort(key=lambda x:(x.w,x.page,x.order))
    need(len({(x.w,x.page,x.order) for x in lines})==len(lines))
    return lines,exposure


def paired(rows,arm):
    book={(x.w,x.key()):x for x in rows}
    need(len(book)==len(rows))
    out={}
    for x in rows:
        if x.w!='IT':
            continue
        y=book.get(('ZL',x.key()))
        if y and len(x.slots)==len(y.slots):
            need((x.page,x.sheet,x.split,x.fold)==(y.page,y.sheet,y.split,y.fold))
            overlap=set(x.pairs(arm))&set(y.pairs(arm))
            if overlap:
                out[x.key()]=overlap
    return out


def count(lines,arm,shared):
    byword=defaultdict(set)
    bypair=defaultdict(set)
    sheetpairs=defaultdict(set)
    for x in lines:
        for i in x.ids(arm):
            byword[x.slots[i]].add(x.fold)
        for i in x.pairs(arm):
            ab=x.slots[i:i+2]
            bypair[ab].add(x.fold)
            sheetpairs[ab].add(x.sheet)
    def summary(sub):
        used=[x for x in sub if x.pairs(arm)]
        events=[(x,i,x.slots[i:i+2]) for x in used for i in x.pairs(arm)]
        freq=Counter(ab for x,i,ab in events)
        matched=[x for x in used if x.key() in shared]
        return dict(ordinary=len(sub),groups=len({x.group for x in used}),sheets=len({x.sheet for x in used}),
                    sides=len({x.page for x in used}),lines=len(used),
                    tokens=sum(len(x.ids(arm)) for x in sub),
                    paired_tokens=sum(len(set(x.pairs(arm))|{i+1 for i in x.pairs(arm)}) for x in used),
                    pairs=len(events),distinct_pairs=len(freq),recurrent_types=sum(n>1 for n in freq.values()),
                    multisheet_types=sum(len(sheetpairs[t])>1 for t in freq),
                    cross_sheet=sum(len(sheetpairs[t])>1 for _,_,t in events),
                    other_fold=sum(bool(bypair[t]-{x.fold}) for x,i,t in events),
                    unseen_target=sum(not (byword[t[1]]-{x.fold}) for x,i,t in events),
                    common_lines=len(matched),common_sheets=len({x.sheet for x in matched}),
                    common_pairs=sum(len(shared[x.key()]) for x in matched))
    out={label:summary([x for x in lines if x.split==label]) for label in ('train','validation')}
    out['all']=summary(lines)
    out['folds']=[summary([x for x in lines if x.fold==k]) for k in range(5)]
    by=defaultdict(list)
    for x in lines:
        by[x.sheet,x.split].append(x)
    out['sheet_split']={h+'/'+s:summary(v) for (h,s),v in by.items()}
    for key in ('ordinary','lines','pairs','tokens','unseen_target','other_fold','common_pairs'):
        need(out['all'][key]==sum(t[key] for t in out['folds'])==sum(t[key] for t in out['sheet_split'].values()))
    return out


def reconciliation(lines):
    out={}
    old={}
    for w in source.VERSIONS:
        bank=[x for x in lines if x.w==w]
        primary=[x for x in bank if x.rule=='strict']
        old[w]={x.key():x.slots for x in primary if x.loc!='f111r.14'}
        actual=len(bank),len(old[w]),sum(map(len,old[w].values()))
        need(actual=={'IT':(2978,2511,22002),'ZL':(2979,1092,8721)}[w])
        out[w]=dict(ordinary=len(bank),cheshire=actual[1:],current=len(primary),
                    split_rules={s:Counter(x.rule for x in bank if x.split==s) for s in ('train','validation')},
                    all_seams=sum(len(x.slots)-1 for x in bank),
                    intact_eligible=sum(len(x.slots)-1 for x in primary))
    same=[x for k,x in old['IT'].items() if old['ZL'].get(k)==x]
    need(len(same)==704 and sum(map(len,same))==5380)
    out['cheshire_shared']=[len(same),sum(map(len,same))]
    return out


def save(name,item):
    data=(json.dumps(item,sort_keys=True,separators=(',',':'))+'\n').encode()
    path=OUT/(name+'.json')
    if path.exists():
        need(path.read_bytes()==data)
    else:
        with path.open('xb') as f:
            f.write(data)
    return sha256(data).hexdigest()


def plan():
    g,d=source.scope()
    a=folds(d)
    need(len(a)==48 and set(a.values())==set(range(5)))
    return d,a


def main(command):
    d,a=plan()
    OUT.mkdir(parents=True,exist_ok=True)
    spec=dict(sources=source.VERSIONS,metadata=source.roster.META,snapshot_attributes=source.ID,
              split_sha256=source.gate.SOURCE_SHA256,design=d,folds=a)
    if command=='roster':
        print('metadata only',len(d),len(a),Counter(a.values()),save('roster',spec))
        return
    need(command=='inventory' and (OUT/'roster.json').is_file())
    pin=save('roster',spec)
    design,rows=source.read()
    need(design==d)
    lines,exp=project(rows,a)
    counts=reconciliation(lines)
    for w in source.VERSIONS:
        counts[w]['builder_eligible']=sum(r['eligible'] for r in exp if r['w']==w)
    receipt=dict(roster=pin,controls=counts)
    for arm in ('strict','local'):
        shared=paired(lines,arm)
        receipt[arm]={w:count([x for x in lines if x.w==w],arm,shared) for w in source.VERSIONS}
        need(receipt[arm]['IT']['all']['common_pairs']==receipt[arm]['ZL']['all']['common_pairs'])
    receipt['exposure']=save('exposure',exp)
    print('inventory verified',save('coverage',receipt))
    for arm in ('strict','local'):
        for w,z in receipt[arm].items():
            print(arm,w,z['all'])


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(2)
    main(sys.argv[1])
