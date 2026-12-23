"""U. Neutral in-memory example only. No read adapter."""
import sys,json,copy
from hashlib import sha256
from collections import Counter

def require(test,reason):
    if not test:raise ValueError(reason)
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')
def decode(b):
    def unique(items):
        require(len(dict(items))==len(items),'duplicate key')
        return dict(items)
    return json.loads(b,object_pairs_hook=unique)
def digest(x):return sha256(canonical(x)).hexdigest()

def source():
    return dict(collection='toy',book='toy1',sheet='toy2',side='R',image=digest('imaginary sheet'),
                version='v1',order=7,region=[20,30,280,68],scope='complete',line='toy-L7')
def content(t,uncertain):
    return dict(raw=t,digest=digest(t),spaces=[i for i,c in enumerate(t) if c.isspace()],
                uncertain=list(uncertain),notation='literal incl abbreviations',whitespace='verbatim')
def make():
    def entry(tag,t,unc):
        return dict(event=tag,where=source(),at=1,parents=[],help='none',origin='original',
                    policy='toy-literal-v1',data=content(t,unc))
    a=entry('first','ax  b\u0304\tc',[1,2])
    b=entry('second','ay b\u0304\tc',[1])
    r=dict(event='resolve',at=3,parents=['first','second'],data=content('ax b\u0304\tc',[]),
           kind='comparison',seen=['first','second'],where=source(),sampling='all',policy='toy-literal-v1')
    z=dict(event='revision',at=2,parents=['first'],data=content('ax b\u0304\tc',[1]),
           kind='correction',seen=['first'],where=source(),sampling='single',policy='toy-literal-v1')
    return dict(schema=1,anchor=source(),distinct=True,prior_access=False,overlap='custodian attested',
                training='excluded',rights='invented',entries=[a,b],changes=[z],resolution=r)
def validate(doc):
    require(set(doc)=={'schema','anchor','distinct','prior_access','overlap','training','rights','entries','changes','resolution'}
            and doc['schema']==1 and doc['rights']=='invented','format')
    require(doc['prior_access'] is False and doc['distinct'] is True and doc['overlap']=='custodian attested'
            and doc['training']=='excluded','independence')
    require(len(doc['entries'])==2,'no pair')
    ref=doc['anchor']
    require(set(ref)==set(source()) and all(ref.values()) and ref['scope']=='complete' and
            type(ref['order']) is int and ref['order']>0 and len(bytes.fromhex(ref['image']))==32,'anchor')
    x,y,X,Y=ref['region']
    require(0<=x<X and 0<=y<Y,'extent')
    events=doc['entries']+doc['changes']+[doc['resolution']]
    history={};child=set()
    original=[a['event'] for a in doc['entries']]
    for i,a in enumerate(events):
        key=a['event']
        require(type(key)==str and key and key not in history,'version collision')
        require(a['where']==ref,'no exact overlap')
        require(a['policy']=='toy-literal-v1','rules')
        t=a['data'];raw=t['raw']
        require(type(raw)==str and raw.strip() and '\n' not in raw and '\r' not in raw,'line')
        require(t['digest']==digest(raw),'changed bytes')
        require(t['spaces']==[j for j,c in enumerate(raw) if c.isspace()] and t['whitespace']=='verbatim','spacing')
        require(t['notation']=='literal incl abbreviations','normalization')
        require(all(type(j)==int and 0<=j<len(raw) for j in t['uncertain']) and
                sorted(set(t['uncertain']))==t['uncertain'],'offsets')
        require(type(a['at'])==int and a['at']>0,'timestamp')
        if i<2:
            require(not a['parents'] and a['origin']=='original' and a['help']=='none','derived')
        else:
            parents=a['parents']
            require(all(k in history and history[k]<a['at'] for k in parents),'history')
            if i==len(events)-1:
                require(a['kind']=='comparison' and a['sampling']=='all' and
                        a['seen']==parents==original,'resolution')
            else:
                require(a['kind']=='correction' and len(parents)==1 and parents[0] not in child and
                        a['seen']==parents and a['sampling']=='single' and a['at']<events[-1]['at'],'revision')
                child.add(parents[0])
        history[key]=a['at']
    return canonical(doc)
def ledger(docs):
    seen={};loss=Counter()
    for d in docs:
        try:
            raw=validate(d)
            k=canonical(d['anchor'])
            require(k not in seen,'duplicate line' if seen.get(k)==raw else 'conflicting history')
            seen[k]=raw
        except (ValueError,KeyError,TypeError,AttributeError) as exc:
            loss[str(exc) if isinstance(exc,ValueError) else 'malformed']+=1
    return len(seen),loss

def test():
    doc=make()
    buf=validate(doc)
    assert validate(decode(buf))==buf and decode(buf)==doc
    assert doc['entries'][0]['data']['spaces']==[2,3,6]
    bad=[]
    def change(path,v):
        d=copy.deepcopy(doc);a=d
        for k in path[:-1]:a=a[k]
        a[path[-1]]=v
        bad.append(d)
    for val in ['normalized','inferred','consensus']:change(['entries',0,'origin'],val)
    for field,v in [('scope','fragment'),('order',8),('line','toy-L7b'),('region',[20,80,280,100]),('image',digest('changed'))]:
        change(['entries',1,'where',field],v)
    change(['entries',1,'event'],'first')
    change(['resolution','parents'],['revision','second'])
    change(['changes',0,'parents'],['resolve'])
    change(['entries',0,'data','raw'],'ax b\u0304\tc')
    change(['entries',1,'data','spaces'],[])
    change(['entries',0,'data','uncertain'],[50])
    change(['entries',1,'help'],'shared OCR')
    change(['prior_access'],None)
    change(['distinct'],None)
    change(['training'],'unknown')
    change(['entries'],doc['entries'][:1])
    change(['entries',1,'data'],content('a\nb',[]))
    change(['entries',1,'data','notation'],'expanded')
    change(['entries',1,'policy'],'normalized')
    change(['changes'],doc['changes']+[dict(doc['changes'][0],event='fork')])
    for d in bad:assert ledger([d])[0]==0
    other=make()
    other['resolution']['data']=content('az bc',[])
    n,loss=ledger([doc,doc,other,*bad])
    assert n==1 and sum(loss.values())==len(bad)+2 and loss['conflicting history']==1
    try:decode(b'{"t":1,"t":2}')
    except ValueError:pass
    else:raise AssertionError
    print('accepted',n,'rejected',sum(loss.values()),dict(loss))
if __name__=='__main__':test()
