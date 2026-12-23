"""Descriptive cross-check only after surface keys are frozen. No text output."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_train_prefix as m
from collections import Counter,defaultdict
from fractions import Fraction as F
import re


def hp(feats):
    return any(f.startswith('Form=') and 'HPref' in f[5:].split(',') for f in feats.split('|'))


def main():
    raw=m.TRAIN.read_bytes()
    words,edges,_=m.parse(raw)
    ids=[int(t[12:]) for t in raw.decode().splitlines() if t.startswith('# sent_id = ')]
    assert ids==list(range(906,4911))
    bypos={e.pos:e for e in edges}
    multiplicity=Counter(e.key for e in edges)
    plain=defaultdict(set)
    marked=defaultdict(set)
    lemmas=defaultdict(set)
    data={}
    tags=Counter()
    for pos,(r,w,bad) in words.items():
        h=hp(r[5])
        assert h==bool(re.search(r'(?:^|\|)Form=(?:[^|,]+,)*HPref(?:,|\||$)',r[5]))
        b=m.base(w)
        lm=m.norm(r[2])
        if h:
            tags['total']+=1
            tags['loss.'+(bad or ('nonliteral' if not m.mark(w) else 'eligible' if pos in bypos else 'no_pair'))]+=1
            tags['combined']+=int(any(f.startswith('Form=') and ',' in f for f in r[5].split('|')))
        tags['h-dash']+=int(w.startswith(('h-','h‐','h‑')))
        tags['punctuation']+=int(r[3]=='PUNCT')
        tags['missing lemma']+=int(lm=='_')
        tags['missing UPOS']+=int(r[3]=='_')
        tags['FEATS absent']+=int(r[5]=='_')
        if not bad and b[0] in m.V:
            flag=m.mark(w)
            data[pos]=(b,flag,lm,h)
            if lm!='_':
                (marked if flag else plain)[b].add(lm)
                lemmas[w].add(lm)
    print('inventory',dict(tags))
    tables=defaultdict(list)
    flagtable=Counter()
    for p,(b,flag,lm,h) in data.items():
        r,w,bad=words[p]
        anypair=p in bypos
        if anypair:
            prev=words[p[0],p[1]-1][0]
            for attr in ['Typo','Abbr','Foreign']:
                flagtable[attr]+=int(any(attr+'=Yes' in v[5].split('|') for v in (prev,r)))
            flagtable['no lemma']+=int(any(v[2]=='_' for v in (prev,r)))
            flagtable['X']+=int(any(v[3]=='X' for v in (prev,r)))
        tables['marked' if flag else 'plain'].append(p)
        if flag:
            def add(k):
                tables[k].append(p)
            add('feature' if h else 'unflagged')
            if r[5]=='_':add('no feats')
            if r[1]!=w:add('case/normalization')
            if r[1].startswith('H'):add('capital H')
            if len(lemmas[w])>1:add('h homograph')
            if len(lemmas[b])>1:add('base homograph')
            if lm==w:add('lexical')
            if lm==b:add('lemma exact')
            if lm in plain[b]:add('same lemma plain')
            if lm==b and lm in plain[b]:
                add('strict')
                if len(lemmas[w])==len(lemmas[b])==1:add('strict unambiguous')
                if h:add('strict tagged')
            if lm=='_':add('no lemma')
            elif not plain[b]:add('not attested plain')
            elif lm not in plain[b]:add('different lemma')
            if h and lm!=b:add('tag and mismatch')
            if h and lm==w:add('tag and lexical')
            if not h and lm!=w:add('no tag, lemma differs from literal')
        elif h:
            tables['plain tagged'].append(p)
    print('pair flags either side',dict(flagtable))
    for k in ['marked','plain','feature','unflagged','no feats','case/normalization','capital H',
              'h homograph','base homograph','lexical','lemma exact','same lemma plain','strict',
              'strict unambiguous','strict tagged','no lemma','not attested plain','different lemma',
              'tag and mismatch','tag and lexical','no tag, lemma differs from literal','plain tagged']:
        v=tables[k]
        def count(v):
            e=[bypos[t] for t in v if t in bypos]
            return [len(v),len({data[t][0] for t in v}),len({t[0] for t in v}),
                    len({x.key[0] for x in e}),len({x.key for x in e}),sum(x.end in m.V for x in e)]
        kept=[t for t in v if t in bypos]
        one=[t for t in kept if multiplicity[bypos[t].key]==1]
        print(k,count(v)[:3],count(kept),count(one),'NCII',*[sum(ids[p[0]]<=2924 for p in w)
                                                              for w in (v,kept,one)])
    for k in ('all','unique'):
        roster=[e for e in edges if k=='all' or multiplicity[e.key]==1]
        print(k,'raw predecessors',len({e.left for e in roster}),'stripped',len({e.key[0] for e in roster}))
        print('spelling flags',Counter((e.h,hp(words[e.pos][0][5])) for e in roster
            if any('Typo=Yes' in words[e.pos[0],j][0][5] for j in [e.pos[1]-1,e.pos[1]])))
        # Post-selection audit. Never let an automated flag create a singleton.
        certain=[e for e in roster if all('Typo=Yes' not in words[e.pos[0],j][0][5]
                                        for j in (e.pos[1]-1,e.pos[1]))]
        stats,p=m.describe(certain)
        print('non-typo support only',dict(stats),*[float(v) for v in p])
        for opt in ('equal','exact','uniqueLemma'):
            sel=defaultdict(list)
            for e in roster:
                b,flag,lm,h=data[e.pos]
                if lm!='_' and (opt=='equal' or lm==b) and (opt!='uniqueLemma' or
                    len(lemmas['h'+b])==len(lemmas[b])==1):
                    sel[b,lm].append(e)
            matches=[v for v in sel.values() if 0<sum(e.h for e in v)<len(v)]
            active=[v for v in matches if 0<sum(e.end in m.V for e in v)<len(v)]
            sizes=lambda sets:[len(sets),len({v[0].key[1] for v in sets}),
                sum(map(len,sets)),sum(e.h for v in sets for e in v),
                len({e.key[0] for v in sets for e in v})]
            directions=Counter()
            for v in active:
                n,y,z,a=m.shape(v)
                directions[(a*n>z*y)-(a*n<z*y)]+=1
            print(opt,'matched',sizes(matches),'variable',sizes(active),directions)
        # Concentration in the pair types carrying the marked evidence.
        grouped=m.makecells(roster)
        contribution=[]
        for b,v in grouped.items():
            n,y,z,a=m.shape(v)
            contribution.append(F(a)-F(z*y,n))
        top_row=grouped[m.top(Counter(e.key[1] for e in roster))]
        print('top frequency shape',m.shape(top_row),'positive share',float(max(contribution)/sum(x for x in contribution if x>0)))
    repeated=[v for v in m.by(edges,lambda e:e.key).values() if len(v)>1]
    print('repeated marked key counts',sum(any(t.h for t in v) for v in repeated),
          'top four ranked by marks (marks,slots,cued,HPref,strict)',
          sorted([(sum(t.h for t in v),len(v),int(v[0].end in m.V),
                   sum(data[t.pos][3] for t in v),sum(t.pos in tables['strict'] for t in v))
                  for v in repeated],reverse=True)[:4])
    assert len(tables['marked'])==sum(len(tables[k]) for k in ['same lemma plain','different lemma','not attested plain','no lemma'])


if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['train']
    main()
