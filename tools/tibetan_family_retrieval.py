"""Historical family retrieval using the pinned Chronicle and the prior block split."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
from tools.tibetan_particle_transfer import RAW, PINS, plain, segments, source, mode

OUT = Path('results/preparation/tibetan_particle_transfer')
ONSETS = ('g','gy','ky')


def held_families():
    text=(RAW/'otdo_Pt_1287.html').read_bytes()
    assert sha256(text).hexdigest()==PINS[1287]
    body=text.decode().split('class="textBody1">',1)[1].split('</div>',1)[0]
    blocks=re.findall(r'\((\d+)\)\s*</span>(.*?)<br\b',body,re.S)
    assert [int(n) for n,_ in blocks]==list(range(1,537))
    rows=defaultdict(list)
    unknown=0
    for n,line in blocks:
        if (int(n)-1)//67%2==0:continue
        words=[plain(w) for w in segments(line)]
        unknown+=words.count(None)
        for j,w in enumerate(words):
            m=re.fullmatch("(gy|ky|g)([aeiou].*)",w or '')
            if not m:continue
            onset,rem=m.groups()
            head=words[j-1] if j else None
            units=re.findall("tsh|kh|ch|th|ph|ng|ny|ts|dz|zh|sh|.",head or '')
            ctx=words[j-3:j-1]+words[j+1:j+3] if j>=3 and j+2<len(words) else []
            rows[rem].append(dict(head=head,coda=units[-1] if units else None,
                context=tuple(ctx) if len(ctx)==4 and all(ctx) else None,
                position=0 if j<=4 else 1 if j<=12 else 2,majority=1,onset=onset))
    counts={r:[sum(x['onset']==o for x in rs) for o in ONSETS] for r,rs in sorted(rows.items())}
    offered=[k for k,c in counts.items() if all(c) and k!='i']
    matched=[k for k in offered if k!='is' and all(b<=2*a and a<=2*b for a,b in zip(counts[k],counts['is']))]
    return rows,dict(held_counts=counts,offered=offered,matched=matched,masked_or_punctuation=unknown)


def lev(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1):
            cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]


def run(rank):
    rows,inv=held_families()
    path=OUT/'companion_inventory.json'
    data=json.dumps(inv,indent=2,sort_keys=True)+'\n'
    if not rank:
        path.write_text(data)
        print({k:v for k,v in inv.items() if k!='held_counts'},len(inv['held_counts']))
        return
    assert path.read_text()==data
    offered=inv['offered']
    held=[r for k in offered for r in rows[k]]
    heads={r['head'] for r in held if r['head']}
    ctx={r['context'] for r in held if r['context']}
    fit=[r for r in source(1287)[1] if r['arm']=='fit']
    train=[r for r in fit if r['head'] and r['head'] not in heads and r['context'] not in ctx]
    fields=('coda','position','majority')
    models={f:defaultdict(Counter) for f in fields}
    for r in train:
        for f in fields:models[f][r[f]][r['truth'][:-1]]+=1
    scores={f:{} for f in (*fields,'spelling')}
    detail={}
    for k in offered:
        detail[k]={}
        for f in fields:
            counts={o:Counter() for o in ONSETS}
            for r in rows[k]:
                p=mode(models[f].get(r[f],Counter())) if r['head'] else None
                counts[r['onset']]['missing_call' if p is None else 'correct' if p==r['onset'] else 'wrong']+=1
            scores[f][k]=sum(Fraction(v['correct'],v.total()) for v in counts.values())/3
            detail[k][f]=counts
        d=[lev(o+'i',o+k) for o in ONSETS]
        scores['spelling'][k]=-sum(d)
    decisions={}
    for arm,options in [('present',offered),('absent',[k for k in offered if k!='is'])]:
        decisions[arm]={}
        for f,v in scores.items():
            top=max((v[k] for k in options),default=None)
            ties=[k for k in options if v[k]==top]
            accept=bool(ties) and len(ties)==1 and (top>=-3 if f=='spelling' else top>Fraction(1,2))
            decisions[arm][f]=dict(top=ties,call=ties[0] if accept else None,
                target_rank=1+sum(v[k]>v['is'] for k in options) if arm=='present' else None)
    result=dict(fit=len(fit),usable_fit=len(train),omitted_incomplete_families=len(inv['held_counts'])-len(offered)-1,
                scores={f:{k:str(s) for k,s in d.items()} for f,d in scores.items()},counts=detail,decisions=decisions)
    (OUT/'companion_retrieval.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['fit'],result['usable_fit'],decisions)


if __name__=='__main__':run(sys.argv[1]=='rank')
