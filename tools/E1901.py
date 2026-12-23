"""Compare whole-word reuse with orthographic models of editorial segmentation."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import exp2, fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1900 as partition

line = partition.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1901'
REG = 'data/metadata/E1901_registration.json'
PROTOCOL = 'experiments/E1901_LEXICAL_EDITORIAL_SEGMENTATION_PROTOCOL.md'
CODE = 'tools/E1901.py'








LAWS=('EDGE','SPELL','LEX')
MARGIN=partition.MARGIN
fixture=partition.fixture


def lexical_score(spelling_score,counts,word):
    total,n_types,inventory=counts
    if not n_types:
        return spelling_score
    count=inventory[word]
    backoff=log2(n_types)+spelling_score
    log_mass=partition.logsum([log2(count),backoff]) if count else backoff
    return log_mass-log2(total+n_types)


class LexicalLineLaw(partition.LineLaw):
    def __init__(self,entries,rows,audit):
        super().__init__(entries,rows,audit)
        counts=defaultdict(Counter)
        for r in entries:
            for word in r['tokens']:
                counts[len(word)][self.model.convert(word)]+=1
        self.known={word for c in counts.values() for word in c}
        self.lexicon={n:(c.total(),len(c),c) for n,c in counts.items()}
        self.empty_lexicon=(0,0,Counter())

    def score(self,raw,cuts,budget):
        text=self.model.convert(raw)
        count=len(text)
        assert len(cuts)>=2
        nodes,topology,source,sink=partition.graph(count)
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
                    start_cut=self.ratios[text[end-1],text[end]][1]/partition.LN2 if end<count else 0.
                    w=width_score+(self.log_continue if end<count else 0.)
                    lexical=lexical_score(emission,self.lexicon.get(n,self.empty_lexicon),text[start:end])
                    pieces[key]=(w+start_cut,w+emission,w+lexical)
                for z,f in zip(log_factors,pieces[key],strict=True):
                    z.append((b,f))
            for k,z in zip(graph_by_law,log_factors,strict=True):
                k[a]=z
        output=[]
        actual=set(cuts)
        for weighted in graph_by_law:
            score,predicted,marginals=partition.solve(nodes,weighted,source,sink,tuple(cuts),self.audit)
            assert score<=1e-10
            guess=set(predicted)
            correct=len(guess&actual)
            output.append(dict(score=score,exact=guess==actual,true_cuts=len(actual),predicted_cuts=len(guess),
                correct_cuts=correct,brier=fsum((p-(j in actual))**2 for j,p in enumerate(marginals,1))/len(marginals),
                high=sum(p>=.9 for p in marginals),high_correct=sum(p>=.9 and j in actual for j,p in enumerate(marginals,1)),
                predicted=predicted))
        return output


def summarize(groups,seed,audit,minimum_groups=25,minimum_lines=200):
    supported=len(groups)>=minimum_groups and sum(map(len,groups.values()))>=minimum_lines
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
    pairs=(('LEX','SPELL'),('LEX','EDGE'),('SPELL','EDGE'))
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
        majority=dict(FAMILIAR=defaultdict(list),UNFAMILIAR=defaultdict(list))
        training={}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fit=[r for r in src.values() if r['fold']!=held]
            held_lines=[(l,r) for l,r in src.items() if r['fold']==held]
            assert not ({r['group'] for r in fit}&{r['group'] for _,r in held_lines})
            train=[r for r in rows if r['fold']!=held]
            law=LexicalLineLaw(fit,train,audit)
            decision_hash=sha256()
            for locus,r in held_lines:
                tokens=r['tokens']
                cuts=tuple(accumulate(map(len,tokens[:-1])))
                predictions=law.score(''.join(tokens),cuts,budget)
                decision_hash.update(encode([locus,cuts,[q.pop('predicted') for q in predictions]]))
                groups[r['group']].append(predictions)
                known_words=sum(law.model.convert(w) in law.known for w in tokens)
                panel='FAMILIAR' if 2*known_words>len(tokens) else 'UNFAMILIAR'
                majority[panel][r['group']].append(predictions)
            training[str(held)]=dict(train_lines=len(fit),query=len(held_lines),width_limit=law.maximum,
                                     decision_hash=decision_hash.hexdigest())
            checkpoint(dict(view=view,fold=held,train_lines=len(fit),query=len(held_lines)))
        geometry=[(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        secondary={k:summarize(z,1901050+100*i+20*j,audit,15,100) for j,(k,z) in enumerate(majority.items())}
        views[view]=summarize(groups,1901000+100*i,audit)|dict(training=training,secondary=secondary,
            line_geometry_sha=sha256(encode(geometry)).hexdigest(),
            original_words=sum(len(r['tokens']) for r in src.values()))
    support=all(z['support'] for z in views.values())
    comparisons=('LEX_minus_SPELL','LEX_minus_EDGE')
    wins=support and all(all(z['contrasts'][c]['score']['passes'] and z['contrasts'][c]['exact']['passes']
                              for c in comparisons) for z in views.values())
    improves_spelling=support and all(z['contrasts']['LEX_minus_SPELL']['score']['passes'] and
                    z['contrasts']['LEX_minus_SPELL']['exact']['passes'] for z in views.values())
    status=('UNASSESSABLE' if not support else 'LEXICAL' if wins else
            'IMPROVES_SPELLING_ONLY' if improves_spelling else 'OPEN')
    return dict(outcome='LEXICAL_EDITORIAL_SEGMENTATION_'+status,
                decision=dict(status=status,lexical=wins,improves_spelling=improves_spelling),
                views=views,source_policy_counts=policy)



def qualify():
    partition.qualify()
    a,b,c=(0,),(1,),(2,)
    probabilities={a:.2,b:.3,c:.5}
    counts=(4,2,Counter({a:1,b:3}))
    result={w:exp2(lexical_score(log2(p),counts,w)) for w,p in probabilities.items()}
    assert abs(fsum(result.values())-1.)<1e-12
    assert abs(result[c]-(2/6)*probabilities[c])<1e-12
    assert abs(result[b]-(3+2*probabilities[b])/6)<1e-12
    assert lexical_score(-2,(0,0,Counter()),c)==-2.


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
        checks=['exhaustive partition oracle','smoothed lexical normalization and unseen fallback','both full-size invented phases']))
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
