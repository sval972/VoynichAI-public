"""Detect and localize historical space removals when one true piece is unseen."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1860 as known, E1897 as inverse

base,page,encode = known.base,known.page,known.encode
fusion,historical = known.fusion,known.historical
SOURCE = known.SOURCE
OUT = 'results/E1898'
REG = 'data/metadata/E1898_registration.json'
PROTOCOL = 'experiments/E1898_UNSEEN_PIECE_SPACE_PROTOCOL.md'
CODE = 'tools/E1898.py'
FORMS = known.FORMS



LAWS = ('FUSE','SPELL','MIX')


def scope(word,stock,widths,alphabet):
    if word in stock or any(c not in alphabet for c in word):
        return None
    cuts=[i for i in range(1,len(word)) if i in widths and len(word)-i in widths]
    if len(cuts)<2:
        return None
    return cuts,sum(word[:i] in stock and word[i:] in stock for i in cuts)


def match_cases(rows,form,stock,widths,alphabet,budget):
    pools = [defaultdict(list),defaultdict(list)]
    forms_by_arm = [set(),set()]
    stats = Counter()
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        words=r['forms'][form]
        for j,w in enumerate(words):
            value=scope(w,stock,widths,alphabet)
            if value is not None:
                _,known_cuts=value
                pools[1][r['page'],len(w),known_cuts].append((w,None,r['run'],j))
                forms_by_arm[1].add(w)
                stats['intact']+=1
        for j,(a,b) in enumerate(zip(words,words[1:])):
            if (a in stock)==(b in stock):
                continue
            w=a+b
            value=scope(w,stock,widths,alphabet)
            if value is not None and len(a) in value[0]:
                pools[0][r['page'],len(w),value[1]].append((w,len(a),r['run'],j))
                forms_by_arm[0].add(w)
                stats['injected']+=1
    conflict=forms_by_arm[0]&forms_by_arm[1]
    stats['conflicting_types']=len(conflict)
    matches=[]
    for key in sorted(pools[0].keys()&pools[1].keys()):
        chosen=[]
        for arm in (0,1):
            ordered=sorted(pools[arm][key],key=lambda q:(sha256(encode([form,arm,key,q[2],q[3]])).hexdigest(),q[2],q[3]))
            seen=set(conflict)
            unique=[]
            for row in ordered:
                if row[0] not in seen:
                    seen.add(row[0])
                    unique.append(row)
            chosen.append(unique)
        matches.extend((key,a,b) for a,b in zip(*chosen))
    stats['matched']=len(matches)
    return matches,dict(stats)


def masses(word,law,probability):
    encoded=law.shared.convert(word)
    n=len(encoded)
    widths=law.fusion.lengths
    prior=law.fusion.convolution[2][n]
    whole,spell={},{}
    for j in range(1,n):
        if j in widths and n-j in widths:
            a,b=encoded[:j],encoded[j:]
            whole[j]=law.fusion.words[a]*law.fusion.words[b]/prior
            spell[j]=widths[j]*widths[n-j]/prior*probability(a)*probability(b)
    return probability(encoded),(whole,spell,{j:(whole[j]+spell[j])/2 for j in spell})


def decision(odds,positive,negative,true_cut):
    mass=positive if odds>0 else negative
    best=max(mass.values())
    choices=[j for j,v in mass.items() if best>0 and abs(best-v)<=best*1e-12]
    accept=len(choices)==1 and known.log_assignment(abs(odds))>=log2(.8) and best>=.8*fsum(mass.values())
    return accept,accept and odds>0 and choices[0]==true_cut


def score_pairs(pairs,law,audit,budget):
    probability=inverse.spelling_mass(law,audit)
    groups=defaultdict(list)
    identity=sha256()
    for i,((page,width,known_count),p,q) in enumerate(pairs):
        if i%100==0:
            budget()
        bp,positive=masses(p[0],law,probability)
        bn,negative=masses(q[0],law,probability)
        assert positive[0][p[1]]==0.
        assert sum(bool(v) for v in positive[0].values())==sum(bool(v) for v in negative[0].values())==known_count
        assignments,acc,joint,decisions=[],[],[],[]
        for x,y in zip(positive,negative,strict=True):
            px,py=fsum(x.values()),fsum(y.values())
            odds=log2((bp+px)/bp)-log2((bn+py)/bn)
            score=known.log_assignment(odds)
            assignments.append(score)
            acc.append(1. if odds>1e-12 else 0. if odds< -1e-12 else .5)
            if not x[p[1]]:
                joint.append(None)
            else:
                joint.append(score+log2(x[p[1]]/px))
            decisions.append(decision(odds,x,y,p[1]))
        groups[page].append((assignments,acc,joint,decisions))
        identity.update(encode([page,width,known_count,p[2],p[3],p[1],q[2],q[3]]))
    return groups,identity.hexdigest()


def summarize(groups,seed,audit):
    ledger={}
    for page,rows in groups.items():
        n=len(rows)
        assignment=[fsum(z[0][i] for z in rows)/n for i in range(len(LAWS))]
        accuracy=[fsum(z[1][i] for z in rows)/n for i in range(len(LAWS))]
        joint=[None]+[fsum(z[2][i] for z in rows)/n for i in (1,2)]
        decisions=[[sum(z[3][i][j] for z in rows) for j in range(2)] for i in range(len(LAWS))]
        ledger[page]=dict(pairs=n,assignment=assignment,accuracy=accuracy,joint=joint,decisions=decisions)
    n=len(ledger)
    pairs=sum(z['pairs'] for z in ledger.values())
    support=n>=25 and pairs>=200
    result=dict(pages=n,pairs=pairs,support=support,ledger=ledger,detectors={},contrasts={})
    if n<2:
        return result
    for i,name in enumerate(LAWS):
        accepted,correct=[sum(v['decisions'][i][j] for v in ledger.values()) for j in range(2)]
        result['detectors'][name]=dict(accuracy=fsum(v['accuracy'][i] for v in ledger.values())/n,
            assignment=fsum(v['assignment'][i] for v in ledger.values())/n,
            joint=None if i==0 else fsum(v['joint'][i] for v in ledger.values())/n,
            accepted=accepted,correct=correct,inverse=accepted>=100 and 10*correct>=9*accepted)
    contrasts=(('SPELL',None),('SPELL','FUSE'),('MIX',None),('MIX','FUSE'),('MIX','SPELL'))
    for i,(a,b) in enumerate(contrasts):
        left=LAWS.index(a)
        right=LAWS.index(b) if b else None
        values={g:z['assignment'][left]-(z['assignment'][right] if b else -1.) for g,z in ledger.items()}
        effect=fusion.effects.effect(values,seed+i,audit)[0]
        effect['passes']=support and min(effect['mean'],*effect['deletion'])>.025 and effect['range'][0]>0.
        result['contrasts'][a+'_minus_'+(b or 'BLIND')]=effect
    return result


def evaluate(aligned,runs,audit,budget,checkpoint,owned):
    rows,policy=historical.historical.paired_runs(BytesIO(aligned),BytesIO(runs),audit,budget,not owned)
    views={}
    for i,form in enumerate(FORMS):
        groups,coverage={},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train=[r for r in rows if r['fold']!=held]
            query=[r for r in rows if r['fold']==held]
            assert not ({r['page'] for r in train}&{r['page'] for r in query})
            fit=[dict(word=w,role=0,locus=r['run'],i=j) for r in train for j,w in enumerate(r['forms'][form])]
            stock={r['word'] for r in fit}
            law=fusion.Law(fit,audit)
            pairs,counts=match_cases(query,form,stock,law.fusion.lengths,law.shared.alphabet,budget)
            data,identity=score_pairs(pairs,law,audit,budget)
            assert not groups.keys()&data.keys()
            groups.update(data)
            coverage[str(held)]=counts|dict(match_identity=identity)
            checkpoint(dict(form=form,fold=held,pages=len(data),**counts))
        views[form]=summarize(groups,1898000+100*i,audit)|dict(coverage=coverage)
    support=all(v['support'] for v in views.values())
    qualified=[]
    for law in ('SPELL','MIX'):
        if support and all(v['contrasts'][law+'_minus_BLIND']['passes'] and
            v['contrasts'][law+'_minus_FUSE']['passes'] and v['detectors'][law]['accuracy']>.55
            for v in views.values()):
            qualified.append(law)
    localizes=[law for law in qualified if all(v['detectors'][law]['inverse'] for v in views.values())]
    status=('UNASSESSABLE' if not support else 'DETECTS_AND_LOCATES' if localizes else
            'DETECTS_ONLY' if qualified else 'OPEN')
    return dict(outcome='UNSEEN_PIECE_SPACE_'+status,
                decision=dict(status=status,detects=qualified,detects_and_locates=localizes),
                views=views,source_policy_counts=policy['statuses'])


def fixture():
    records,runs=[],[]
    known_words=[chr(97+i)*2 for i in range(16)]
    for i in range(123):
        page=f'ownedpage{i}'
        fold=historical.historical.historical.fold(page)
        f=chr(97+fold)
        for j in range(83):
            x=chr(102+j%11)
            a=known_words[(j//11+j)%16]
            b=f+x
            intact=x+f+known_words[(j//11+3*j)%16]
            line_id=f'l{j}'
            words=['a','bbb',a,b,'bbb',intact,'a',known_words[(j+5)%16]]
            ids=[]
            for word in words:
                d=word+'v' if len(word)!=4 else word[:2]+'v'+word[2:]+'v'
                rid=f'r{len(records)}'
                records.append(dict(record_id=rid,byte_start=len(records),page_event_path=page,
                    line_event_path=line_id,status='accepted',facs=word,dipl=d,**{'class':'marked_changed'},
                    outside_chunks=['',''],spans=[dict(facs=dict(text=word),dipl=dict(text=d))]))
                ids.append(rid)
            runs.append(dict(run_id=f'run{len(runs)}',record_ids=ids,page_event_path=page,line_event_path=line_id))
    return tuple(b''.join(map(encode,z)) for z in (records,runs))


def qualify():
    inverse.qualify()
    assert decision(4.,{1:.1,2:.9},{1:.9,2:.1},2)==(True,True)
    assert decision(-4.,{1:.1,2:.9},{1:.9,2:.1},2)==(True,False)
    assert decision(4.,{1:.5,2:.5},{1:.9,2:.1},2)==(False,False)
    fit=[dict(word=w,role=0,locus=i,i=0) for i,w in enumerate(('a','bb','bbb','ab','c','cc'))]
    query=[dict(page='p',run='r',forms={'facs':['bb','ca','bcbb']})]
    for audit in (False,True):
        law=fusion.Law(fit,audit)
        pairs,c=match_cases(query,'facs',{r['word'] for r in fit},law.fusion.lengths,law.shared.alphabet,lambda:None)
        assert c['matched']==1 and pairs[0][0]==('p',4,0)
        z,_=score_pairs(pairs,law,audit,lambda:None)
        scores,_,joint,_=z['p'][0]
        assert scores[0]==-1. and joint[0] is None
        assert all(b<=a<=0. for a,b in zip(scores[1:],joint[1:],strict=True))


def run_once(sources,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,historical.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for path,h in sources.items():
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='HISTORICAL_E013_DERIVED')))
                journal.flush()
                consumed.append(path)
                inputs.append(historical.read(path,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        sources = {}
        for i,z in enumerate(fixture()):
            p = out+f'/invented_{i}.jsonl.gz'
            with gzip.open(ROOT/p,'xb') as stream:
                stream.write(z)
            sources[p] = base.sha(p)
        for audit in (False,True):
            receipt = run_once(sources,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert r['source_policy_counts']['accepted']>=59158
        assert all(z['support'] and len(z['detectors'])==len(LAWS) for z in r['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matching on width and familiar cuts','blind FUSE when familiar support is absent','hidden assignment and cut forecasts',
                'both complete invented phases']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    print(json.dumps(run_once(SOURCE,OUT,audit,freeze)))


if __name__=='__main__':
    main()
