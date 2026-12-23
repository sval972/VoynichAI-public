"""Score whole-line editorial partitions when every space is hidden."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, combinations
from math import exp2, fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1889 as endpoints, E1876 as known

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1900'
REG = 'data/metadata/E1900_registration.json'
PROTOCOL = 'experiments/E1900_FULL_EDITORIAL_SEGMENTATION_PROTOCOL.md'
CODE = 'tools/E1900.py'







LAWS=('WIDTH','EDGE','SPELL','AUG')
FIXED_EDGE_STRENGTH=.5
LN2=log(2.)
MARGIN=.025
NEG=-float('inf')
fixture=endpoints.fixture


def logsum(values):
    if not values:
        return NEG
    roof=max(values)
    return roof+log2(fsum(exp2(v-roof) for v in values))


def most_likely(values):
    if not values:
        return NEG,()
    score=max(t[0] for t in values)
    index=min(p for q,p in values if score-q<=1e-10)
    return score,index


def graph(length):
    # 0 at the source, 1 after opening, 2 after another word, 3 at the sink.
    edges=defaultdict(list)
    source=(0,0)
    sink=(length,3)
    for j in range(1,length-1):
        edges[source].append(((j,1),0))
    for i in range(1,length-1):
        for j in range(i+1,length):
            edges[i,1].append(((j,2),1))
    for i in range(2,length):
        for j in range(i+1,length+1):
            edges[i,2].append(((j,2) if j<length else sink,1 if j<length else 2))
    nodes=sorted({source,sink,*edges,*[v for out in edges.values() for v,_ in out]})
    return nodes,dict(edges),source,sink


def solve(nodes,edges,source,sink,truth,audit):
    incoming=defaultdict(list)
    for a,targets in edges.items():
        for b,w in targets:
            incoming[b].append((a,w))
    forward={source:0.}
    backward={sink:0.}
    for node in nodes[1:]:
        forward[node]=logsum([forward[a]+w for a,w in incoming[node] if forward[a]!=NEG])
    for node in reversed(nodes[:-1]):
        backward[node]=logsum([backward[b]+w for b,w in edges.get(node,()) if backward[b]!=NEG])
    z=backward[source] if audit else forward[sink]
    assert abs(forward[sink]-backward[source])<1e-9
    marginals=[0.]*(sink[0]-1)
    for a,targets in edges.items():
        if forward[a]==NEG:
            continue
        for b,w in targets:
            if b!=sink and backward[b]!=NEG:
                marginals[b[0]-1]+=exp2(forward[a]+w+backward[b]-z)
    assert all(-1e-10<=p<=1.+1e-10 for p in marginals)
    marginals=[min(1.,p) for p in marginals]
    if audit:
        viterbi={sink:(0.,())}
        for node in reversed(nodes[:-1]):
            viterbi[node]=most_likely([(w+viterbi[b][0],(b[0],*viterbi[b][1]))
                for b,w in edges.get(node,()) if viterbi[b][0]!=NEG])
        best=viterbi[source][1]
    else:
        viterbi={source:(0.,())}
        for node in nodes[1:]:
            viterbi[node]=most_likely([(viterbi[a][0]+w,(*viterbi[a][1],node[0]))
                for a,w in incoming[node] if viterbi[a][0]!=NEG])
        best=viterbi[sink][1]
    cursor,truth_score=source,0.
    for j,end in enumerate((*truth,sink[0])):
        dest=(end,min(j+1,2)) if end<sink[0] else sink
        truth_score+=next(v for b,v in edges[cursor] if b==dest)
        cursor=dest
    return truth_score-z,best[:-1],marginals


class LineLaw:
    def __init__(self,entries,rows,audit):
        self.audit=audit
        samples=[]
        self.widths=[Counter() for _ in range(3)]
        for r in entries:
            words=r['tokens']
            for i,w in enumerate(words):
                role=0 if i==0 else 2 if i==len(words)-1 else 1
                samples.append((w,role))
                self.widths[role][len(w)]+=1
        self.model=spelling.Spelling(samples,audit)
        self.log_continue=log2((len(samples)-len(entries))/len(samples))
        self.ratios=known.cell_ratios(known.joins.paired_counts(rows,self.model.convert),self.model.size,audit)
        self.maximum=max(map(max,self.widths))
        self.log_width_totals=[log2(z.total()+1) for z in self.widths]
        self.log_symbol=lru_cache(maxsize=50000)(self.log_symbol)

    def log_symbol(self,n,i,previous,role,c):
        if self.audit:
            return log2(float(self.model.rational(n,i,previous,role,c)))
        return log2(self.model.distribution(n,i,previous,role)[0][c])

    def score(self,raw,cuts,budget):
        text=self.model.convert(raw)
        count=len(text)
        assert len(cuts)>=2
        nodes,topology,source,sink=graph(count)
        graph_by_law=[{} for _ in LAWS]
        unigram=[0.]
        for c in text:
            unigram.append(unigram[-1]+self.log_symbol(self.maximum+1,0,(),1,c))
        pieces={}
        for a,targets in topology.items():
            budget()
            log_factors=[[] for _ in LAWS]
            start=a[0]
            for b,role in targets:
                end=b[0]
                n=end-start
                key=start,end,role
                if key not in pieces:
                    width_score=(log2(self.widths[role][n]+exp2(-n)) if self.widths[role][n] else -n)
                    width_score-=self.log_width_totals[role]
                    if n>self.maximum:
                        emission=unigram[end]-unigram[start]
                    else:
                        emission=fsum(self.log_symbol(n,i,text[start+max(0,i-2):start+i],role,text[start+i])
                                      for i in range(n))
                    start_cut=self.ratios[text[end-1],text[end]][1]/LN2 if end<count else 0.
                    w=width_score+(self.log_continue if end<count else 0.)
                    pieces[key]=(w,w+start_cut,w+emission,w+emission+FIXED_EDGE_STRENGTH*start_cut)
                for z,f in zip(log_factors,pieces[key],strict=True):
                    z.append((b,f))
            for k,z in zip(graph_by_law,log_factors,strict=True):
                k[a]=z
        output=[]
        actual=set(cuts)
        for weighted in graph_by_law:
            score,predicted,marginals=solve(nodes,weighted,source,sink,tuple(cuts),self.audit)
            assert score<=1e-10
            guess=set(predicted)
            correct=len(guess&actual)
            output.append(dict(score=score,exact=guess==actual,true_cuts=len(actual),predicted_cuts=len(guess),
                correct_cuts=correct,brier=fsum((p-(j in actual))**2 for j,p in enumerate(marginals,1))/len(marginals),
                high=sum(p>=.9 for p in marginals),high_correct=sum(p>=.9 and j in actual for j,p in enumerate(marginals,1)),
                predicted=predicted))
        return output


def summarize(groups,seed,audit):
    supported=len(groups)>=25 and sum(map(len,groups.values()))>=200
    ledger={}
    for g,rows in groups.items():
        n=len(rows)
        values={}
        for i,law in enumerate(LAWS):
            vectors=[x[i] for x in rows]
            sizes=[z['true_cuts']+1 for z in vectors]
            values[law]=dict(score=fsum(x['score']/m for x,m in zip(vectors,sizes,strict=True))/n,
                exact=sum(z['exact'] for z in vectors)/n,
                brier=fsum(z['brier'] for z in vectors)/n,
                counts={k:sum(z[k] for z in vectors) for k in
                    ('true_cuts','predicted_cuts','correct_cuts','high','high_correct')})
        ledger[g]=dict(lines=n,models=values)
    pairs=(('AUG','SPELL'),('AUG','EDGE'),('SPELL','WIDTH'),('EDGE','WIDTH'),('SPELL','EDGE'))
    contrasts={}
    for j,(a,b) in enumerate(pairs):
        if len(groups)>=2:
            report={}
            for k,(metric,margin) in enumerate((('score',MARGIN),('exact',.01))):
                d={g:r['models'][a][metric]-r['models'][b][metric] for g,r in ledger.items()}
                e=effects.effect(d,seed+5*j+k,audit)[0]
                e['passes']=supported and min(e['mean'],*e['deletion'])>margin and e['range'][0]>0
                report[metric]=e
            contrasts[a+'_minus_'+b]=report
    models={}
    if ledger:
        for law in LAWS:
            vals=[r['models'][law] for r in ledger.values()]
            models[law]={k:fsum(z[k] for z in vals)/len(vals) for k in ('score','exact','brier')}
            models[law]['counts']={k:sum(z['counts'][k] for z in vals) for k in vals[0]['counts']}
    return dict(groups=len(ledger),lines=sum(z['lines'] for z in ledger.values()),support=supported,
                contrasts=contrasts,models=models,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for i,(view,src) in enumerate(entries.items()):
        rows=spelling.project(src,audit,budget)
        groups=defaultdict(list)
        training={}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fit=[r for r in src.values() if r['fold']!=held]
            held_lines=[(l,r) for l,r in src.items() if r['fold']==held]
            assert not ({r['group'] for r in fit}&{r['group'] for _,r in held_lines})
            train=[r for r in rows if r['fold']!=held]
            law=LineLaw(fit,train,audit)
            decision_hash=sha256()
            for locus,r in held_lines:
                tokens=r['tokens']
                cuts=tuple(accumulate(map(len,tokens[:-1])))
                predictions=law.score(''.join(tokens),cuts,budget)
                decision_hash.update(encode([locus,cuts,[q.pop('predicted') for q in predictions]]))
                groups[r['group']].append(predictions)
            training[str(held)]=dict(train_lines=len(fit),query=len(held_lines),width_limit=law.maximum,
                                     decision_hash=decision_hash.hexdigest())
            checkpoint(dict(view=view,fold=held,train_lines=len(fit),query=len(held_lines)))
        geometry=[(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[view]=summarize(groups,1900000+100*i,audit)|dict(training=training,
            line_geometry_sha=sha256(encode(geometry)).hexdigest(),
            original_words=sum(len(r['tokens']) for r in src.values()))
    support=all(z['support'] for z in views.values())
    comparisons=('AUG_minus_SPELL','AUG_minus_EDGE')
    wins=support and all(all(z['contrasts'][c]['score']['passes'] and z['contrasts'][c]['exact']['passes']
                              for c in comparisons) for z in views.values())
    status='UNASSESSABLE' if not support else 'AUGMENTED' if wins else 'OPEN'
    return dict(outcome='FULL_EDITORIAL_SEGMENTATION_'+status,decision=dict(status=status,augmented=wins),
                views=views,source_policy_counts=policy)


def qualify():
    nodes,top,src,sink=graph(7)
    edges={a:[(b,-(b[0]-a[0])*.3-.1*b[0]) for b,_ in out] for a,out in top.items()}
    paths=[]
    for k in range(2,7):
        for cuts in combinations(range(1,7),k):
            a=src
            weights=[]
            for i,j in enumerate((*cuts,7)):
                b=(j,min(i+1,2)) if j<7 else sink
                weights.append(dict(edges[a])[b])
                a=b
            paths.append((cuts,fsum(weights)))
    total=fsum(exp2(w) for _,w in paths)
    target=(2,4)
    expected=exp2(dict(paths)[target])/total
    for audit in (False,True):
        score,best,prob=solve(nodes,edges,src,sink,target,audit)
        assert abs(exp2(score)-expected)<1e-12
        assert best==min(c for c,w in paths if max(x[1] for x in paths)-w<=1e-10)
        assert all(abs(p-fsum(exp2(x) for c,x in paths if j in c)/total)<1e-12
                   for j,p in enumerate(prob,1))
    # A three-sign line forces every break under the common minimum count.
    nodes,t,src,sink=graph(3)
    weighted={a:[(b,-1.) for b,_ in out] for a,out in t.items()}
    assert solve(nodes,weighted,src,sink,(1,2),False)==(0.,(1,2),[1.,1.])


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as f:
            for r,split,folds in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert p['lines']>=(600 if name.startswith('ZL') else 1400)
            assert p['support'] and p['contrasts']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive partition oracle','forward and backward MAP and marginals','both full-size invented phases']))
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
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
