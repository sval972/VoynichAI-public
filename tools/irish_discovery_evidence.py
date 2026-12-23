"""Post-decision TRAIN evidence. Never exports a form, key or sentence."""
import sys
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_prefix_discovery as m


def forms(feats):
    return {v for f in feats.split('|') if f.startswith('Form=') for v in f[5:].split(',')}


def profile(rows,tags,c,cue):
    lems=defaultdict(set)
    for w,l,_ in tags.values():
        if l!='_':
            lems[w].add(l)
    for i,j,left,_,b,z in rows:
        if not z:
            continue
        w,l,features=tags[i,j]
        assert w==c+b
        lab='lexical' if l==w else ('positive' if l==b and b in lems[b] else 'other')
        ambiguity=int(len(lems[w])>1)+2*int(len(lems[b])>1)
        yield b,lab,ambiguity,left[-1] in cue,forms(features),l==b


def ratio(a,b):
    return round(a/b,8) if b else None


def tab(v):
    classes=('positive','lexical','other')
    cross={k:[0,0] for k in classes}
    flagged={k:[0,0] for k in classes}
    multi={k:[0]*4 for k in classes}
    audit=Counter()
    for b,lab,a,call,features,stripped in v:
        cross[lab][call]+=1
        multi[lab][a]+=1
        if 'HPref' in features:
            flagged[lab][call]+=1
        audit.update(features)
    fn,tp=cross['positive']
    tn,fp=cross['lexical']
    n=tp+fp+fn+tn
    assert n+sum(cross['other'])==len(v)
    return dict(total=len(v),bases=len({row[0] for row in v}),defined=n,classes=cross,
                ambiguous=multi,hpref=flagged,features=dict(audit),
                literal_strip=sum(row[-1] for row in v),
                precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),accuracy=ratio(tp+tn,n),
                majority=ratio(max(tp+fn,tn+fp),n))


def audit(rows,tags,c,cue):
    v=list(profile(rows,tags,c,cue))
    out={}
    for key,z in [('full',v),('unambiguous',[x for x in v if not x[2]])]:
        shared={x[0] for x in z if x[1]=='positive'} & {x[0] for x in z if x[1]=='lexical'}
        out[key]=tab(z)
        out[key+'_shared']=tab([x for x in z if x[0] in shared])
    out['forced_mark']=sum(x[0].startswith(c) for x in v)
    return out


def toys():
    rows=[(0,j,l,'hx') for j,l in enumerate(['ta','be','ma','me','sa'])]
    tags={(0,i):('hx',lemma,'Form=A,HPref' if lemma=='x' else '_')
          for i,lemma in enumerate(['x','x','hx','hx','_'])}
    tags[0,7]=('x','x','_')
    t=audit(list(m.slots(rows,'h')),tags,'h',{'a'})
    s=t['full_shared']
    assert s==t['full'] and s['defined']==4 and s['bases']==1
    assert s['classes']=={'positive':[1,1],'lexical':[1,1],'other':[0,1]}
    assert s['precision']==s['recall']==s['majority']==s['accuracy']==.5
    assert s['hpref']['positive']==[1,1] and t['unambiguous']['total']==0
    assert tab([])['recall'] is None
    del tags[0,7]
    assert audit(list(m.slots(rows,'h')),tags,'h',{'a'})['full']['defined']==2
    print('lemma contrasts passed')


def run():
    saved=m.read('donors')
    transfer=m.read('transfer')
    data,txt,tags=m.get(True)
    result={}
    for label,record in transfer.items():
        d,c,opening,mode,how=label.split('/')
        if how!='set' or c not in ('h',saved[d]['unique_set']['winner']):
            continue
        r='A' if d=='N' else 'N'
        selected=m.choose(list(m.slots(data[r],c,opening=='vowel')),mode)
        value=audit(selected,tags[r],c,set(record['cue']))
        assert value['full']['total']==record['full']['marks']
        result[label]=value
        if c!='h' and mode=='unique':
            local=m.choose(list(m.slots(data[d],c)),mode)
            result[label+'/donor_description']=audit(local,tags[d],c,set(record['cue']))
    for r in m.POOLS:
        pairs=[list(m.slots(data[r],'h',u)) for u in (False,True)]
        openmap={row[:2]:row[3:5] for row in pairs[0]}
        changes=sum(openmap[row[:2]]!=row[3:5] for row in pairs[1])
        a,b=[{row[:2] for row in m.choose(rows,'unique')} for rows in pairs]
        result[r]=dict(changed_key=changes,common_selected=len(a&b),open_only=len(a-b),vowel_only=len(b-a))
    m.release('evidence',result)


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['invented']:
        toys()
    elif sys.argv[1:]==['evidence']:
        run()
    else:
        raise ValueError
