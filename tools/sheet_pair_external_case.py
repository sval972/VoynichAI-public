"""E2412 bounded practice reader for two named, previously exposed TRAIN sources."""
from pathlib import Path
from string import ascii_letters
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_prose import projected
from sheet_pair_layouts import need,layout,overlay,sections,perturb,report,OUT,PIN

ALPHABET=ascii_letters+'Þïþƕ'
VIEWS=('plain','spelling','spacing')


def assess(d,w,sec,words,variant):
    need(variant in VIEWS)
    seq=words if variant=='plain' else perturb(words,variant)
    need(len(seq)==len(words) and all(seq))
    if variant=='spacing':
        need(''.join(seq)==''.join(words))
    if variant=='spelling':
        need(list(map(len,seq))==list(map(len,words)))
    rows=overlay(w,d,seq,sec)
    results=report(rows,'strict',alphabet=ALPHABET)
    return dict(model=results['support'],shifts=[results['fit'][f]['training_shifts'] for f in range(5)],
                changed_slots=sum(a!=b for a,b in zip(seq,words,strict=True)),layout_pin=PIN)


def main(tag):
    if tag=='check':
        from check_sheet_pair_model import fixture
        d=[]
        for r in fixture():
            d.append((dict(w='mock',side=r.page,group=r.group,split=r.split,sheet=r.sheet,
                           fold=r.fold,source_lines=[r.order,r.order],address=r.loc,kind=r.kind,
                           rule='strict',slots=8,usable=list(range(8))),r.hand))
        for variant in VIEWS:
            v=assess(d,'mock',dict.fromkeys((p['side'] for p,h in d),'S'),['ab','Þz','C','ïƕ']*40,variant)
            need(v['model']['all']['n']==140 and (v['changed_slots']==0)==(variant=='plain'))
        print('invented external projection and three treatments passed')
        return
    need(tag in ('Latin','Gothic'))
    words=projected(tag)
    need(len(words)==26176 and set(''.join(words))<=set(ALPHABET))
    section=sections()
    for w in ('ZL','IT'):
        d=layout(w)
        n=sum(x['slots'] for x,h in d)
        for variant in VIEWS:
            p=OUT/('external_'+tag+'_'+w+'_'+variant+'.json')
            if p.exists():
                old=json.loads(p.read_bytes())
                need((old['language'],old['reading'],old['variant'],old['layout_pin'])==(tag,w,variant,PIN))
                continue
            start=time.process_time()
            result=assess(d,w,section,words[:n],variant)
            need(result['model']['all']['n']=={'IT':19502,'ZL':7640}[w])
            result.update(language=tag,reading=w,variant=variant)
            with p.open('xb') as f:
                f.write((json.dumps(result,sort_keys=True)+'\n').encode())
            print(tag,w,variant,round(time.process_time()-start,2),'CPU seconds',flush=True)


if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit(2)
    main(sys.argv[1])
