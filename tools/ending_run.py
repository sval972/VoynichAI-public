"""Exclusive E2424 stages. Only predict and grade use the guarded corpus reader."""
import sys,gzip,json
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ending_frame as f,ending_laws as m,ending_check as checks
import ending_eval as ev,ending_audit as audit
from ending_frame import OUT,VIEWS,need,encode,write,sha,read

def table(w,lines,support):
    desc,x,y=f.frame(lines,'predict')
    need(not y and f.capacity(desc,x)==support)
    slots,_=f.mask(lines)
    data=[]
    for fold in range(5):
        fit=[t for p,t in slots if p[4]!=fold]
        direct=checks.oracle(fit)
        for i,(k,base,trained) in enumerate(x):
            if k!=fold:continue
            need(i==len(data))
            d=m.forecast(trained,base)
            direct(base,d)
            tag=f'{w}/{fold}/{i}'
            controls=m.controls(d,tag)
            checks.verify_controls(d,tag,controls)
            d['shuffle']=controls
            data.append(d)
    return data

def grades(lines,frame):
    desc,_,y=f.frame(lines,'join')
    need(desc==frame)
    train={}
    for k in range(5):
        v=set()
        for r in lines:
            if r.fold!=k:v.update(t for t in r.slots[1:-1] if t and len(t)>=5)
        train[k]=(v,{t[:-2] for t in v})
    alt=[]
    for r in lines:
        v,b=train[r.fold]
        for i,t in enumerate(r.slots):
            if 0<i<len(r.slots)-1 and t and len(t)>=5 and t not in v and t[:-2] in b:
                alt.append(([r.loc,r.kind,i,r.sheet,r.fold,r.split,r.rule],t))
    alt.sort(key=lambda a:a[0][4])
    need([p for p,t in alt]==[p[:7] for p in desc['positions']])
    need(y==[25*m.ABC.index(t[-2])+m.ABC.index(t[-1]) for p,t in alt])
    return y

def lock():
    f.verify('admission.json')
    f.verify('method.json')
    return sha((OUT/'method.json').read_bytes())
def packed(w,receipt):
    b=(OUT/(w+'.gz')).read_bytes()
    need(sha(b)==receipt[w])
    return json.loads(gzip.decompress(b))
def main(mode):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode)
    need(mode in ['preflight','predict','simulate','grade','verify'])
    pin=lock()
    frame=read('support.json')
    need(all(frame[w]['summary']['ok'] for w in VIEWS))
    pos={w:frame[w]['frame']['positions'] for w in VIEWS}
    if mode in ('preflight','predict'):
        need(all(not (OUT/x).exists() for x in ['predict.start','IT.gz','ZL.gz','forecasts.json','simulate.start',
            'sim_IT.json','sim_ZL.json','sensitivity.json','grade.start','answers.json','result.json','audit.json']))
        if mode=='preflight':return print('unused',pin)
        write('predict.start',pin)
        lines=f.input_lines()
        receipt={'freeze':pin}
        for w in VIEWS:
            data=table(w,[l for l in lines if l.w==w],frame[w])
            b=gzip.compress(encode(data),compresslevel=2,mtime=0)
            receipt[w]=sha(b)
            with (OUT/(w+'.gz')).open('xb') as out:out.write(b)
            need(packed(w,receipt)==data)
            print(w,len(data),len(b),receipt[w],flush=True)
        return write('forecasts.json',receipt)
    receipt=read('forecasts.json')
    need(pin==receipt['freeze']==read('predict.start'))
    stamp=sha(encode(receipt))
    if mode=='simulate':
        write('simulate.start',stamp)
        out={'forecast':stamp}
        for w in VIEWS:
            pred=packed(w,receipt)
            sims=ev.sensitivity(w,pred,pos[w])
            audit.moments(pred,pos[w],sims)
            write('sim_'+w+'.json',sims)
            out[w]=sha(encode(sims))
            print(w,{k:{t:x for t,x in v.items() if t!='draws'} for k,v in sims['summary'].items()},flush=True)
        return write('sensitivity.json',out)
    sensitivity=read('sensitivity.json')
    need(stamp==sensitivity['forecast']==read('simulate.start'))
    for w in VIEWS:
        data=packed(w,receipt)
        sim=read('sim_'+w+'.json')
        need(sha(encode(sim))==sensitivity[w])
        audit.moments(data,pos[w],sim)
    auth=sha(encode(sensitivity))
    if mode=='grade':
        write('grade.start',auth)
        lines=f.input_lines()
        common=set.intersection(*(set(tuple(t[:6]) for t in z) for z in pos.values()))
        answers={}
        results={}
        for w in VIEWS:
            data=packed(w,receipt)
            answers[w]=grades([l for l in lines if l.w==w],frame[w]['frame'])
            results[w]=ev.score(w,data,pos[w],answers[w],common)
        write('answers.json',answers)
        write('result.json',results)
    need(read('grade.start')==auth)
    y=read('answers.json')
    result=read('result.json')
    for w in VIEWS:
        audit.audit(packed(w,receipt),pos[w],y[w],result[w])
    record=dict(chain=auth,result=sha(encode(result)),answers=sha(encode(y)),
                both=all(result[w]['screen']['passed'] for w in VIEWS))
    if mode=='grade':write('audit.json',record)
    need(read('audit.json')==record)
    print(record,{w:result[w]['screen'] for w in VIEWS})
if __name__=='__main__':
    need(len(sys.argv)==2)
    main(sys.argv[1])
