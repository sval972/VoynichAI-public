"""E2412-scoped eligibility. Grades and predictions sent down separate paths."""
import sys,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import sheet_pair_coverage as cov,sheet_pair_layouts as layout,sheet_pair_model as baseline
from sheet_pair_input import need
from same_word_capacity import pins
import ending_laws as law

OUT=ROOT/'reports/ending_transfer'
VIEWS=('IT','ZL')
def encode(x):return (json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def write(name,obj):
    b=encode(obj)
    with (OUT/name).open('xb') as io:io.write(b)
    need((OUT/name).read_bytes()==b)
def read(name):return json.loads((OUT/name).read_bytes())
def verify(path):
    for p,h in read(path).items():need(sha((ROOT/p).read_bytes())==h)

def input_lines():
    verify('admission.json')
    pins()
    need(len(law.IX)==625 and len(law.ABC)==25 and law.ABC==baseline.ABC)
    grants,current=cov.source.scope()
    need(len(current)==169 and Counter(grants.values())==Counter(train=47,validation=27))
    info=layout.read('coverage',layout.PIN)
    ro=layout.read('roster',info['roster'])
    fs=cov.folds(current)
    need(fs==ro['folds'] and set(fs.values())==set(range(5)))
    need(current=={k:tuple(v) for k,v in ro['design'].items()})
    design,raw=cov.source.read()
    need(current==design)
    lines,x=cov.project(raw,fs)
    need(x==layout.read('exposure',info['exposure']))
    return lines

def mask(lines):
    eligible=[]
    drop=Counter()
    for l in lines:
        drop['rows_'+l.rule]+=1
        for i,t in enumerate(l.slots):
            if i==0 or i==len(l.slots)-1:drop['outer']+=1
            elif t is None:drop['masked']+=1
            elif len(t)<5:drop['short']+=1
            else:
                need(set(t)<=set(law.ABC))
                eligible.append(([l.loc,l.kind,i,l.sheet,l.fold,l.split,l.rule],t))
    drop['eligible']=len(eligible)
    need(len(set(tuple(z[0][:3]) for z in eligible))==len(eligible))
    return eligible,drop

def frame(lines,mode):
    slots,loss=mask(lines)
    positions=[]
    answers=[]
    words=defaultdict(set)
    inputs=[]
    per=[]
    digest=[]
    for f in range(5):
        tokens=[t for p,t in slots if p[4]!=f]
        other={p[3] for p,t in slots if p[4]!=f}
        vocab=set(tokens)
        known={t[:-2] for t in vocab}
        batch=[]
        for p,t in slots:
            if p[4]!=f:continue
            need(p[3] not in other)
            if t in vocab:loss['seen']+=1
            elif t[:-2] not in known:loss['unknown_base']+=1
            else:batch.append((p,t))
        keys=sorted({t[:-2] for p,t in batch})
        index={x:len(inputs)+j for j,x in enumerate(keys)}
        fit=law.learn(tokens) if mode!='join' else None
        inputs.extend((f,x,fit) for x in keys)
        digest.append(sha(encode([tokens,keys])))
        for p,t in batch:
            positions.append(p+[index[t[:-2]]])
            words[p[3]].add(t)
            if mode=='join':answers.append(law.IX[t[-2:]])
        per.append(dict(fold=f,fit_n=len(tokens),vocab=len(vocab),fit_bases=len(known),events=len(batch),queries=len(keys)))
    need(loss['eligible']==loss['seen']+loss['unknown_base']+len(positions))
    desc=dict(loss=loss,positions=positions,per_fold=per,inputs=digest,
              unique_sheet={h:len(v) for h,v in words.items()},types=len(set().union(*words.values())),
              split=Counter(p[5] for p in positions),sheet=Counter(p[3] for p in positions),
              gathering=Counter(p[3].split('-')[0] for p in positions))
    return desc,inputs,answers

def capacity(frame,inputs):
    pos=frame['positions']
    details=[]
    changed=set()
    for j,(f,x,fit) in enumerate(inputs):
        d=law.forecast(fit,x)
        if d['tv']>1e-12:changed.add(j)
        details.append(dict(donors=len(d['D']),overlap=d['b'].bit_count(),empty=d['empty'],
                            change=j in changed,T=law.movable(d,'T'),A=law.movable(d,'A')))
    ch=[p for p in pos if p[-1] in changed]
    r=dict(n=len(pos),keys=len(inputs),bases=len({x for _,x,_ in inputs}),changed=len(ch),
           changed_keys=len(changed),changed_bases=len({inputs[j][1] for j in changed}),
           changed_sheets=len({p[3] for p in ch}),changed_splits=Counter(p[5] for p in ch),
           changed_gatherings=len({p[3].split('-')[0] for p in ch}),
           donors=sum(d['donors'] for d in details),overlap=sum(d['overlap'] for d in details),
           no_donor=sum(not d['donors'] for d in details),
           donor_hist=Counter(str(d['donors']) for d in details))
    for k in 'TA':
        r[k]=len({inputs[j][1] for j in changed if details[j][k]})
    r['ok']=r['n']>=150 and r['changed']>=75 and r['changed_bases']>=25 and r['changed_sheets']>=10 and min(r['T'],r['A'])>=10
    return dict(frame=frame,detail=details,summary=r)

def run():
    lines=input_lines()
    output={}
    for w in VIEWS:
        desc,x,y=frame([l for l in lines if l.w==w],'support')
        need(not y)
        out=capacity(desc,x)
        output[w]=out
        print(w,desc['loss'],{k:v for k,v in out['summary'].items() if k!='donor_hist'})
    write('support.json',output)
if __name__=='__main__':
    need(sys.argv[1:]==['count'] and sys.flags.isolated and sys.flags.no_site and __debug__)
    run()
