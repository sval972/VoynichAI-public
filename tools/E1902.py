"""Compare edge-only segmentation between matched transcription fits."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1900 as partition, E1876 as known

line = partition.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1902'
REG = 'data/metadata/E1902_registration.json'
PROTOCOL = 'experiments/E1902_CROSS_WITNESS_EDGES_PROTOCOL.md'
CODE = 'tools/E1902.py'








VIEWS=('ZL_EVA','IT_EVA')
LAWS=('WIDTH','ZL_EDGE','IT_EDGE')
SCORE_MARGIN=.025
EXACT_MARGIN=.03


def common_loci(entries):
    left,right=(entries[v] for v in VIEWS)
    keys=sorted(left.keys()&right.keys())
    common,exclusions={},Counter()
    for l in keys:
        a,b=left[l],right[l]
        assert all(a[k]==b[k] for k in ('page','group','fold'))
        common[l]=a,b
        if a['tokens']==b['tokens']:
            exclusions['agreed']+=1
        elif ''.join(a['tokens'])==''.join(b['tokens']):
            exclusions['same_letters_different_cuts']+=1
        else:
            exclusions['different_letters']+=1
    exclusions['ZL_only']=len(left)-len(keys)
    exclusions['IT_only']=len(right)-len(keys)
    return common,dict(exclusions)


def fit_laws(common,audit):
    widths=[Counter() for _ in range(3)]
    frequency=Counter()
    for _,pair in common:
        for r in pair:
            words=r['tokens']
            for i,w in enumerate(words):
                role=0 if i==0 else 2 if i==len(words)-1 else 1
                widths[role][len(w)]+=1
                frequency.update(w)
    alphabet={s:i for i,s in enumerate(sorted(frequency))}
    unknown=len(alphabet)
    def convert(text):
        return tuple(alphabet.get(c,unknown) for c in text)
    cut_odds=[]
    opportunities=[]
    for vi in range(2):
        rows=[dict(locus=l,i=i,word=w) for l,pair in common
              for i,w in enumerate(pair[vi]['tokens'][1:],1)]
        counts=known.joins.paired_counts(rows,convert)
        opportunities.append(counts[0].total())
        ratios=known.cell_ratios(counts,unknown+1,audit)
        cut_odds.append({k:r[1]/partition.LN2 for k,r in ratios.items()})
    n=sum(c.total() for c in widths)
    log_continue=log2((n-2*len(common))/n)
    return widths,convert,cut_odds,log_continue,opportunities


def score(words,model,audit,budget):
    widths,convert,cut_odds,log_continue,_=model
    text=convert(''.join(words))
    n=len(text)
    cuts=tuple(accumulate(map(len,words[:-1])))
    nodes,topology,source,sink=partition.graph(n)
    paths=[{} for _ in LAWS]
    totals=[log2(c.total()+1) for c in widths]
    for node,targets in topology.items():
        budget()
        weights=[[] for _ in LAWS]
        i=node[0]
        for dest,role in targets:
            j=dest[0]
            d=j-i
            width=(log2(widths[role][d]+exp2(-d)) if widths[role][d] else -d)-totals[role]
            if j<n:
                width+=log_continue
                key=text[j-1],text[j]
                values=width,*(width+z[key] for z in cut_odds)
            else:
                values=(width,)*len(LAWS)
            for output,p in zip(weights,values,strict=True):
                output.append((dest,p))
        for graph,z in zip(paths,weights,strict=True):
            graph[node]=z
    output=[]
    actual=set(cuts)
    for graph in paths:
        log_score,guess,posterior=partition.solve(nodes,graph,source,sink,cuts,audit)
        recovered=set(guess)
        output.append(dict(score=log_score/len(words),exact=recovered==actual,
            correct_cuts=len(recovered&actual),guess_cuts=len(guess),true_cuts=len(cuts),
            brier=fsum((p-(i in actual))**2 for i,p in enumerate(posterior,1))/len(posterior),
            partition=guess))
    return output


def summarize(groups,seed,audit):
    ledger={}
    for g,rows in groups.items():
        n=len(rows)
        ledger[g]=dict(lines=n,models={law:dict(
            **{k:fsum(row[i][k] for row in rows)/n for k in ('score','exact','brier')},
            counts={k:sum(row[i][k] for row in rows) for k in ('correct_cuts','guess_cuts','true_cuts')})
            for i,law in enumerate(LAWS)})
    support=len(groups)>=25 and sum(map(len,groups.values()))>=150
    contrasts={}
    if len(groups)>=2:
        for i,(a,b) in enumerate((('ZL_EDGE','WIDTH'),('IT_EDGE','WIDTH'),('ZL_EDGE','IT_EDGE'))):
            contrasts[a+'_minus_'+b]={}
            for j,metric in enumerate(('score','exact')):
                d={g:z['models'][a][metric]-z['models'][b][metric] for g,z in ledger.items()}
                e=effects.effect(d,seed+2*i+j,audit)[0]
                e['passes']=support and min(e['mean'],*e['deletion'])>SCORE_MARGIN and e['range'][0]>0
                contrasts[a+'_minus_'+b][metric]=e
    models={}
    for law in LAWS:
        vals=[v['models'][law] for v in ledger.values()]
        if vals:
            models[law]={k:fsum(z[k] for z in vals)/len(vals) for k in ('score','exact','brier')}
            models[law]['counts']={k:sum(z['counts'][k] for z in vals) for k in vals[0]['counts']}
    return dict(groups=len(groups),lines=sum(len(z) for z in groups.values()),support=support,
                ledger=ledger,contrasts=contrasts,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    paired,coverage=common_loci(entries)
    groups=defaultdict(list)
    training={}
    for held in sorted({p[0]['fold'] for p in paired.values()}):
        budget()
        fit=[(l,z) for l,z in paired.items() if z[0]['fold']!=held]
        query=[(l,a) for l,(a,b) in paired.items() if a['fold']==held and a['tokens']==b['tokens']]
        assert not ({z[0]['group'] for _,z in fit}&{r['group'] for _,r in query})
        if not fit:
            training[str(held)]=dict(matched_train=0,agreed_query=0,opportunities=[0,0],
                                     partition_hash=sha256(b'').hexdigest())
            continue
        law=fit_laws(fit,audit)
        digest=sha256()
        for l,a in query:
            result=score(a['tokens'],law,audit,budget)
            groups[a['group']].append(result)
            digest.update(encode([l,list(map(len,a['tokens'])),[v.pop('partition') for v in result]]))
        training[str(held)]=dict(matched_train=len(fit),agreed_query=len(query),opportunities=law[-1],
                                 partition_hash=digest.hexdigest())
        checkpoint(dict(fold=held,**training[str(held)]))
    result=summarize(groups,1902000,audit)
    support=result['support'] and all(min(t['opportunities'])>=500 for t in training.values())
    comparisons=result['contrasts']
    score_wins=support and all(comparisons[a+'_minus_WIDTH'][m]['passes'] for a in LAWS[1:] for m in ('score','exact'))
    def equivalent(metric,margin):
        z=comparisons['ZL_EDGE_minus_IT_EDGE'][metric]
        return max(abs(x) for x in [z['mean'],*z['range'],*z['deletion']])<=margin
    portable=score_wins and equivalent('score',SCORE_MARGIN) and equivalent('exact',EXACT_MARGIN)
    status=('UNASSESSABLE' if not support else 'PORTABLE' if portable else
            'BOTH_EDGE_INFORMATIVE' if score_wins else 'OPEN')
    return dict(outcome='CROSS_WITNESS_EDGES_'+status,decision=dict(status=status,informative=score_wins,
        portable=portable),views={'COMMON':result|dict(support=support,training=training,coverage=coverage)},
        source_policy_counts=policy)


def fixture():
    alphabet=aligned.edit.ALPHABET
    codes='123456789abcdefghijklmnopq'
    for row,split,folds in partition.fixture():
        if row['source']!='ZL' or not row['view'].endswith('|strict-v1'):
            continue
        yield row,split,folds
        words=list(row['tokens'])
        if int.from_bytes(sha256(encode(row['locus_id'])).digest()[:2],'big')%4==0 and len(words[2])>1:
            words[2:4]=[words[2][:-1],words[2][-1]+words[3]]
        units=[['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans=[[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        unit_alphabet,digest=edits.projection.SOURCE_INFO['IT']
        yield row|dict(source='IT',view='IT|strict-v1',alphabet=unit_alphabet,
            source_sha256=digest,tokens=words,units=units,spans=spans),split,folds


def qualify():
    partition.qualify()
    x=dict(page='p',group='g',fold=0,tokens=['a','ab','b'])
    y=x|dict(tokens=['aa','b','b'])
    z=x|dict(tokens=['aa','a','a'])
    pairs,coverage=common_loci({'ZL_EVA':{'a':x,'b':x,'c':x,'d':x},
                                'IT_EVA':{'a':x,'b':y,'c':z,'e':x}})
    assert len(pairs)==3
    assert coverage==dict(agreed=1,same_letters_different_cuts=1,different_letters=1,ZL_only=1,IT_only=1)
    entries=[(str(i),(x,x)) for i in range(3)]
    law=fit_laws(entries,False)
    v=score(x['tokens'],law,False,lambda:None)
    assert v[1]==v[2]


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
        v=r['views']['COMMON']
        assert v['support'] and v['lines']>=150
        assert v['coverage']['same_letters_different_cuts']>0
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact locus and grouping correspondence','identical fit and partition oracle','invented full-size audits']))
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
