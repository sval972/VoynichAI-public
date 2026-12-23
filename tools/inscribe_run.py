"""Two exclusive E2423 stages and numeric-only receipt audit."""
import sys,json,gzip,hashlib
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import inscribe_frame as f,inscribe_model as m,inscribe_independent as alt,inscribe_score as stats
from inscribe_frame import OUT,VIEWS,encode,need,write,coverage,layout

def digest(b):return hashlib.sha256(b).hexdigest()
def read(name):return json.loads((OUT/name).read_bytes())
def distinct(s):return s.count(s[0])!=len(s)
def shifts(a,b):
    delta=ord(a[0])-ord(b[0])
    return any(ord(x)-ord(y)!=delta for x,y in zip(a,b,strict=True))

def audit_table(T,pos,cap):
    items=T['questions']
    need(len(pos)==len(items)==cap['n'] and len(set(map(tuple,pos)))==len(pos))
    need(Counter(p[3] for p,r in zip(pos,items) if distinct(r['b']))==cap['per_sheet'])
    for k,(fold,c) in enumerate(zip(T['folds'],cap['folds'],strict=True)):
        rows=[r for r,p in zip(items,pos) if p[4]==k]
        need(fold['fold']==k and len(rows)==c['n'] and len(fold['draws'])==99)
        need(fold['movable']==c['movable'] and fold['types']==c['offered_types'])
        need(sum(distinct(r['b']) for r in rows)==c['changed'])
        for j,d in enumerate(fold['draws']):
            need(d['exchanged']%2==0 and 0<=d['multi']<=d['exchanged']<=fold['movable'])
            need(sum(shifts(r['b'],r['stress'][j]) for r in rows)==d['compared'])
            need(sum(distinct(r['stress'][j]) for r in rows)==d['vs_base'])

def audit_moves(res,items):
    def tops(z):return {i for i in range(len(z)) if max(z)-z[i]<=1e-12}
    need(res['movement']['law']==sum(distinct(r['b']) for r in items))
    need(res['movement']['top']==sum(tops(r['p'])!=tops(r['q']) for r in items))
    for i,s in enumerate(sorted(res['changed_source'])):
        need(res['changed_source'][s]==sum(shifts(r['b'],r['drops'][i]) for r in items))

def predict(lock,d):
    write('forecast_start.json',lock)
    data,inputs,empty=f.intake()
    need(data==d and not any(empty.values()))
    receipt={}
    for w in VIEWS:
        pos=d['positions'][w]
        t=m.table(w,*inputs[w])
        audit_table(t,pos,d['capacity'][w])
        sens=m.sensitivity(w,t['questions'],pos)
        alt.sensitivity(t['questions'],pos,sens)
        data=encode(dict(table=t,sensitivity=sens))
        b=gzip.compress(data,compresslevel=2,mtime=0)
        with (OUT/(w+'.gz')).open('xb') as out:out.write(b)
        need(gzip.decompress((OUT/(w+'.gz')).read_bytes())==data)
        receipt[w]=dict(sha=digest(b),n=len(pos),offers=digest(encode(inputs[w][1])))
        print(w,receipt[w],{k:{a:x for a,x in y.items() if a!='draws'} for k,y in sens['summary'].items()},flush=True)
    write('predicted.json',dict(lock=lock,views=receipt))

def join(d,receipt):
    f.pins()
    _,approved=f.reader.scope()
    design,raw=coverage.source.read()
    need(design==approved and len(design)==169)
    lines,x=coverage.project(raw,coverage.folds(design))
    info=layout.read('coverage',layout.PIN)
    need(x==layout.read('exposure',info['exposure']))
    _,offers,pos,answers=f.prose(lines,True)
    need(pos==d['positions'])
    index={(r['source_id'],r['locus_id']):r for r,_,_ in raw}
    need(len(index)==len(raw))
    for w in VIEWS:
        need(receipt[w]['offers']==digest(encode(offers[w])))
        for p,(k,h,s),j in zip(pos[w],offers[w],answers[w],strict=True):
            loc,kind,i,sheet,fold,split=p
            r=index[w,loc]
            need((kind,split,k,h)==(r['locus_type'],r['split'],fold,sheet))
            z=r['segments']
            valid=coverage.source.admission(r)[1]
            need(i%2 and i>=1 and i+1<len(z)-1 and i in valid and i+1 in valid)
            need(z[i]+z[i+1]==s and len(z[i])==j+2 and 0<=j<len(s)-3)
    return answers

def main(mode):
    need(mode in ['predict','score','verify','preflight'] and sys.flags.isolated and sys.flags.no_site and __debug__)
    f.verify('admission.json')
    f.verify('lock.json')
    lock=digest((OUT/'lock.json').read_bytes())
    d=read('support.json')
    need(all(d['capacity'][w]['ok'] for w in VIEWS))
    if mode in ('predict','preflight'):
        for path in ['forecast_start.json','IT.gz','ZL.gz','predicted.json','score_start.json','grades.json','result.json','audit.json']:
            need(not (OUT/path).exists())
        if mode=='preflight':return print('ready',lock)
        return predict(lock,d)
    receipt=read('predicted.json')
    need(receipt['lock']==read('forecast_start.json')==lock)
    forecast={}
    for w in VIEWS:
        raw=(OUT/(w+'.gz')).read_bytes()
        need(digest(raw)==receipt['views'][w]['sha'] and len(d['positions'][w])==receipt['views'][w]['n'])
        pack=json.loads(gzip.decompress(raw))
        forecast[w]=pack['table']
        audit_table(forecast[w],d['positions'][w],d['capacity'][w])
        alt.sensitivity(forecast[w]['questions'],d['positions'][w],pack['sensitivity'])
    stamp=digest(encode(receipt))
    if mode=='score':
        write('score_start.json',stamp)
        answers=join(d,receipt['views'])
        shared=set.intersection(*(set(map(tuple,p)) for p in d['positions'].values()))
        out={w:stats.score(w,forecast[w],d['positions'][w],answers[w],shared) for w in VIEWS}
        write('grades.json',answers)
        write('result.json',out)
    need(read('score_start.json')==stamp)
    answers=read('grades.json')
    out=read('result.json')
    for w in VIEWS:
        items=forecast[w]['questions']
        need(out[w]['folds']==forecast[w]['folds'])
        alt.check(out[w],items,d['positions'][w],answers[w])
        audit_moves(out[w],items)
        print(w,out[w]['all'],out[w]['wins'],out[w]['pass'])
    seal=dict(predicted=stamp,grades=digest(encode(answers)),result=digest(encode(out)),both=all(out[w]['pass'] for w in VIEWS))
    if mode=='score':write('audit.json',seal)
    need(read('audit.json')==seal)
    print(seal)
if __name__=='__main__':
    need(len(sys.argv)==2)
    main(sys.argv[1])
