"""Separate exposed TRAIN exercises. No identifiers or words leave memory."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json,sys,time
TOOLS=Path(__file__).resolve().parent
ROOT=TOOLS.parent
sys.path.insert(0,str(TOOLS))
sys.path.insert(1,str(ROOT/'src/statistics'))
import lemma_control
import spelling_rectangle as rect
import spelling_contrast as edges

SOURCES={
    'Latin':('20261123_ittb',41136848,'219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e',22775,334407),
    'Gothic':('20261123_gothic_dictionary',3310717,'328b605afa4d7f962e5840eb820723ce661b24ded68dfee482d590defe850639',3387,34983)
}

def guard(limit):
    start=time.process_time()
    used=0
    def check(n=0):
        nonlocal used
        used+=n
        if used>limit or time.process_time()-start>=60:raise TimeoutError
        return used
    return check


def label(t):
    _,_,lemma,pos,feats=t
    case=[f[5:] for f in feats if f.startswith('Case=')]
    number=[f[7:] for f in feats if f.startswith('Number=')]
    if pos!='NOUN' or any(len(x)!=1 or not x[0].isalpha() for x in (case,number)):return None
    return lemma,(case[0],number[0])


def project(raw,check):
    forms=[defaultdict(set),defaultdict(set)]
    paradigms=defaultdict(lambda:defaultdict(set))
    eligible=sent=used=nouns=0
    for i,(_,rows) in enumerate(lemma_control.sentences(raw)):
        sent+=1
        toks,_=lemma_control.eligible(rows)
        eligible+=len(toks)
        assert len({x[0] for x in toks})==len(toks)
        for t in toks[1:]:
            used+=1
            w=t[1]
            tag=label(t)
            forms[(i//100)%2][w].add(tag)
            if tag:
                nouns+=1
                lemma,(case,number)=tag
                if number=='Sing' and case in ('Nom','Acc','Gen'):
                    paradigms[lemma][case].add(w)
        if i%100==0:check()
    return paradigms,forms,dict(sentences=sent,eligible=eligible,after_first=used,tagged_nouns=nouns)


def group(lemma):
    return int.from_bytes(sha256(b'rectangle-lemma-v1\0'+lemma.encode()).digest(),'big')%5


def eligible(P,case):
    return [(group(lemma),next(iter(c['Nom'])),next(iter(c[case])))
            for lemma,c in sorted(P.items()) if len(c['Nom'])==len(c[case])==1]


def score(pairs,check):
    # Predictions made without any test-fold answer. Store calls before scoring.
    ledger=[]
    sizes=[]
    for fold in range(5):
        train=[(a,b) for f,a,b in pairs if f!=fold]
        stock={x for pair in train for x in pair}
        queries=[(i,a) for i,(f,a,_) in enumerate(pairs) if f==fold]
        sizes.append(len(queries))
        for arm in ('plain','edge','private'):
            h=lambda w:rect.code(w,arm)
            fit=rect.predictor([(h(a),h(b)) for a,b in train],check)
            for i,a in queries:
                calls=fit(h(a))
                ledger.append((i,arm,calls,stock))
    assert sum(sizes)==len(pairs) and len(ledger)==3*len(pairs)
    methods=('vote','canonical','context','copy')
    bins=('all','unchanged','changed','novel')
    results={arm:{s:{k:[0,0,0] for k in methods} for s in bins} for arm in ('plain','edge','private')}
    changes={k:Counter() for k in methods}
    raw={}
    for i,arm,calls,stock in ledger:
        _,a,b=pairs[i]
        if arm=='plain':raw[i]=calls
        gold=rect.code(b,arm)
        cats=['all','changed' if a!=b else 'unchanged']
        if a!=b and b not in stock:cats.append('novel')
        for k,w in calls.items():
            orig=rect.code(raw[i][k],arm)
            if arm=='private':assert orig==w
            if arm=='edge' and orig!=w:
                def cls(p):return 'silent' if p is None else ('right' if p==gold else 'wrong')
                changes[k][cls(orig)+'_to_'+cls(w)]+=1
            idx=2 if w is None else int(w!=gold)
            for s in cats:results[arm][s][k][idx]+=1
    for arm,rows in results.items():
        for cat,n in rows.items():
            assert n['vote']==n['canonical'] and len(set(map(sum,n.values())))==1
        for m in methods:
            assert sum(rows['all'][m])==len(pairs)
            assert tuple(map(sum,zip(rows['unchanged'][m],rows['changed'][m])))==tuple(rows['all'][m])
            assert sum(rows['novel'][m])<=sum(rows['changed'][m])
    return dict(folds=sizes,results=results,edge_flips=changes)


def labelled(P,check):
    table={case:score(eligible(P,case),check) for case in ('Acc','Gen')}
    passed=True
    for arm in ('plain','private'):
        stats=[t['results'][arm]['novel'] for t in table.values()]
        n=sum(sum(s['vote']) for s in stats)
        right=sum(s['vote'][0] for s in stats)
        passed &= n>=20 and right*2>=n and right>sum(s['context'][0] for s in stats)
    return dict(table=table,meets=passed,work=check())


def contrast(forms,check):
    d={'plain':[],'edge':[]}
    details=[]
    for i in (0,1):
        offers,info=edges.choices(forms[i],check,10000)
        V=frozenset(forms[1-i])
        info['vocabulary']=len(V)
        for arm in d:
            means,votes,row=edges.direction(V,offers,arm,check)
            d[arm].append(means)
            info[arm]=row
            if arm=='plain':base=votes
            else:
                info['edge_changes']={m:Counter(str(u[j])+'to'+str(v[j])
                    for u,v in zip(base,votes,strict=True) if u[j]!=v[j]) for j,m in enumerate(edges.METHODS)}
        details.append(info)
    both,meets=edges.combine(d['plain'])
    return dict(directions=details,plain=both,edge=edges.combine(d['edge'])[0],meets=meets,work=check())


def invented():
    def token(i,a,b,c='Nom'):
        return '\t'.join([str(i),a,b,'NOUN','_','Case='+c+'|Number=Sing','_','_','_','_'])
    raw='\n'.join([token(1,'pre','p'),token(2,'aa','q'),token(3,'ab','q','Acc'),token(4,'ac','q','Gen')])
    P,F,meta=project(raw.encode(),guard(10))
    assert meta==dict(sentences=1,eligible=4,after_first=3,tagged_nouns=3)
    assert not labelled(P,guard(1000))['meets']
    assert not contrast(F,guard(1000))['meets']
    X=[(i%5,chr(65+i)+'q',chr(65+i)+'z') for i in range(25)]
    W=score(X,guard(200000))
    assert W['results']['plain']['novel']['vote']==[25,0,0]
    assert W['results']['private']==W['results']['plain']
    assert score([(0,'ab','ab'),(1,'ab','ac')],guard(1000))['results']['plain']['all']['vote']==[0,0,2]
    assert label((0,'x','y','NOUN',{'Case=Nom,Acc','Number=Sing'})) is None
    toy={w:{(l,(tag,'Sing'))} for w,l,tag in [('ab','aa','Nom'),('ac','aa','Gen'),('ad','x','Gen')]}
    T=contrast([toy,toy|{'xb':{None},'xc':{None}}],guard(1000))
    assert T['directions'][0]['plain']['wins_losses_ties']['raw']==[1,0,0]
    print('invented both paths passed')


def once():
    out=ROOT/'reports/SPELLING_TRAIN_COUNTS.json'
    results={}
    with out.open('x',encoding='ascii',newline='\n') as f:
        stage='pins'
        try:
            for name,h in (
                (lemma_control,'80fe591c693637efc486b4ecc2153b39e2aeeeafcc8bab5fdb294cadea1e6d76'),
                (rect,'8deeb926027717b7f5fe915449a0da9a54147269fec1ad81f13fe57267327b85'),
                (edges,'38684bdf393c83158d7b03d8052e447e9c07bd58cbe66cd6bc598aca621bbfed')):
                assert sha256(Path(name.__file__).read_bytes()).hexdigest()==h
            projections={}
            for lang,(folder,n,h,ns,nt) in SOURCES.items():
                stage=lang+' intake'
                check=guard(1000000)
                path=ROOT/'results/preparation'/folder/'train2/body.bin'
                assert path.resolve()==path
                raw=path.read_bytes()
                assert len(raw)==n and sha256(raw).hexdigest()==h
                P,F,meta=project(raw,check)
                del raw
                assert meta['sentences']==ns and meta['eligible']==nt
                projections[lang]=(P,F)
                results[lang]=dict(meta=meta)
                check()
            for title,fn,index,cap in [('labelled',labelled,0,12000000),('contrast',contrast,1,50000000)]:
                for lang,data in projections.items():
                    stage=lang+' '+title
                    start=time.process_time()
                    results[lang][title]=fn(data[index],guard(cap))
                    results[lang][title]['cpu']=round(time.process_time()-start,4)
            results['lead']={k:all(results[lang][k]['meets'] for lang in SOURCES) for k in ('labelled','contrast')}
        except BaseException:
            results['incomplete']=stage
            f.write(json.dumps(results,sort_keys=True,indent=1)+'\n')
            sys.exit(1)
        f.write(json.dumps(results,sort_keys=True,indent=1)+'\n')
    print('aggregate complete')


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    if sys.argv[1:]==['invented']:invented()
    elif sys.argv[1:]==['once']:once()
    else:sys.exit(2)
