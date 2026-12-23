"""Pair conditional stretch scores at universally aligned TRAIN word positions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1659 as prior

base, stretch = prior.base, prior.stretch
OUT = 'results/E1660'
REG = 'data/metadata/E1660_registration.json'
PROTOCOL = 'experiments/E1660_PAIRED_STRETCH_PROTOCOL.md'
CODE = 'tools/E1660.py'
SOURCES = {
    'producer': prior.SOURCES['producer'] | {
        'results/E1603/producer.json.gz':'0ff0e790b70ac648c56dd104652dbfadc003fc426b672f19cb70057b28aba16b'},
    'auditor': prior.SOURCES['auditor'] | {
        'results/E1603/auditor_candidate.json.gz':'46ab6cb0be4e42d0af4cbd82548faf34d57feacd76b622fd7ec27eebd66ba0e4'},
}


def index(view):
    words, scores = prior.frame(view)
    identities = {d['locus']:d for d in view['identities']}
    assert len(identities)==len(view['identities'])
    result = {locus:[] for locus in identities}
    for word, score in zip(words,scores,strict=True):
        locus = word['locus']
        assert all(word[k]==identities[locus][k] for k in ('group','page','fold'))
        assert word['position']==len(result[locus])+1
        result[locus].append((word,score))
    assert all(len(result[locus])==d['words'] for locus,d in identities.items())
    return identities,result


def correspondence(line, identity, audit):
    assert line['recorded_tail_sha256']==[d['tail_sha256'] for d in identity]
    assert line['recorded_tail_lengths']==[d['words'] for d in identity]
    assert line['readings']=={v:d['identity'] for v,d in zip(prior.VIEWS,identity,strict=True)}
    assert all(all(line[k]==d[k] for k in ('group','page','fold')) for d in identity)
    n,m = line['recorded_tail_lengths']
    paths = line['paths']
    assert isinstance(paths,int) and paths>0
    candidates = {}
    for i,j,count in line['word_candidates']:
        assert 0<=i<n and 0<=j<m and 0<count<=paths and (i,j) not in candidates
        candidates[i,j] = count
    pairs = [tuple(pair) for pair in line['universal_mapping']]
    if audit:
        assert sorted(pairs)==sorted(k for k,n in candidates.items() if n==paths)
    else:
        assert len(pairs)==sum(n==paths for n in candidates.values()) and all(candidates[p]==paths for p in pairs)
    for axis in (0,1):
        values = [x[axis] for x in pairs]
        assert values==sorted(set(values))
    return pairs


def decision(summaries):
    if all(r['mean']>.05 and r['low']>1e-10 for r in summaries):
        return 'SHARED_CHAIN'
    if all(r['mean']<-.05 and r['high']<-1e-10 for r in summaries):
        return 'SHARED_ONE'
    return 'UNRESOLVED_PAIRED_STRETCH'


def evaluate(geometry,alignment,audit,budget,checkpoint,limits=(35,10)):
    assert geometry['outcome']=='STRETCH_TAIL_CHAIN'
    assert alignment['outcome']=='REPRESENTATION_SENSITIVE_CHANGED_SPELLING_RELATIVES'
    (az,zl),(ai,it) = [index(geometry['views'][v]) for v in prior.VIEWS]
    seen, ledger, scores = set(),[],defaultdict(list)
    totals = Counter()
    for line in alignment['rows']:
        budget()
        locus = line['locus']
        assert locus not in seen
        seen.add(locus)
        pairs = correspondence(line,[az[locus],ai[locus]],audit)
        entry = dict(locus=locus,group=line['group'],page=line['page'],fold=line['fold'],
                     universal=[],unmapped=[],primary=[])
        for axis, view in enumerate((zl,it)):
            have = {pair[axis] for pair in pairs}
            row = [[i,int(w['informative'])] for i,(w,s) in enumerate(view[locus]) if i not in have]
            totals[f'unmapped_{axis}'] += len(row)
            entry['unmapped'].append(row)
        for i,j in pairs:
            (a,sa),(b,sb) = zl[locus][i],it[locus][j]
            eq = a['word_sha256']==b['word_sha256']
            ea,eb = a['informative'],b['informative']
            category = f'{"same" if eq else "changed"}_{int(ea)}{int(eb)}'
            totals[category] += 1
            entry['universal'].append([i,j,category])
            if eq:
                assert all(a[k]==b[k] for k in ('length','mask','occupied','stretches','informative'))
                if ea:
                    pair_scores = [s['conditional_chain_minus_one'] for s in (sa,sb)]
                    assert all(isinstance(x,(int,float)) for x in pair_scores)
                    scores[line['group']].append(pair_scores)
                    entry['primary'].append([i,j,pair_scores])
        ledger.append(entry)
    assert seen==az.keys()&ai.keys()
    unmatched = {v:[[locus,[i for i,(w,_) in enumerate(rows) if w['informative']]]
                    for locus,rows in sorted(view.items()) if locus not in seen]
                 for v,view in zip(prior.VIEWS,(zl,it),strict=True)}
    support = dict(pairs=sum(map(len,scores.values())),groups=len(scores),shared_lines=len(seen))
    checkpoint(dict(stage='PAIRED_STRETCH_SUPPORT',support=support,totals=totals))
    result = dict(support=support,totals=totals,ledger=ledger,unmatched=unmatched)
    if support['pairs']<limits[0] or support['groups']<limits[1]:
        return result | dict(outcome='UNASSESSABLE_PAIRED_STRETCH_SUPPORT')
    boot = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,view in enumerate(prior.VIEWS):
        summaries[view] = boot([dict(group=g,glyphs=len(x),gain_bits=fsum(p[i] for p in x))
                                for g,x in sorted(scores.items())],1660000)
    return result | dict(outcome=decision([s['summary'] for s in summaries.values()]),summaries=summaries)


def run_once(sources,out,audit,freeze):
    phase = 'auditor' if audit else 'producer'
    started = time.monotonic()
    peak, consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,stretch.working_set())
        assert peak<512*1024**2 and time.monotonic()-started<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(stretch.encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            payloads = []
            for path,digest in sources.items():
                journal.write(stretch.encode(dict(path=path,sha256=digest)))
                journal.flush()
                consumed.append(path)
                payloads.append(json.loads(prior.common.historical.historical.read(path,digest)))
                budget()
            result = evaluate(*payloads,audit,budget,checkpoint)
        return stretch.finalize(result,audit,freeze,out,consumed,time.monotonic()-started,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def fixture():
    sizes = [5000,12676]
    views = {v:dict(words=[],identities=[],ledger=[]) for v in prior.VIEWS}
    aligned = []
    for line in range(1650):
        shape = [(7 + int(line < 100)) if line < 700 else 0, 7 + int(line < 1126)]
        context = dict(locus=f'l{line:04}',page=f'p{line%55}',group=f'g{line%55}',fold=line%5)
        identities = []
        for j,(v,n) in enumerate(zip(prior.VIEWS,shape,strict=True)):
            if n==0:
                continue
            identity = context | dict(identity=v,words=n,tail_sha256=sha256(f'{line}/{j}'.encode()).hexdigest())
            identities.append(identity)
            views[v]['identities'].append(identity)
            for i in range(n):
                digest = sha256(f'{line}/{i}/{j if i==1 else 0}'.encode()).hexdigest()
                views[v]['words'].append(context | dict(position=i+1,mask=[1,0,1,1,0],
                    length=5,occupied=3,stretches=2,informative=True,word_sha256=digest))
                views[v]['ledger'].append(context | dict(position=i+1,conditional_chain_minus_one=.10+.01*j))
        if len(identities)==2:
            pairs = [[i,i] for i in range(min(shape)-1)]
            aligned.append(context | dict(readings={d['identity']:d['identity'] for d in identities},
                recorded_tail_sha256=[d['tail_sha256'] for d in identities],recorded_tail_lengths=shape,
                paths=2,universal_mapping=pairs,word_candidates=[p+[2] for p in pairs]+[[len(pairs),len(pairs),1]]))
    assert [len(views[v]['words']) for v in prior.VIEWS]==sizes
    return [dict(outcome='STRETCH_TAIL_CHAIN',views=views),
            dict(outcome='REPRESENTATION_SENSITIVE_CHANGED_SPELLING_RELATIVES',rows=aligned)]


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    payloads = fixture()
    sources = {}
    for i,p in enumerate(payloads):
        path = f'{out}/invented_{i}.json.gz'
        base.write(path,p,True)
        sources[path] = base.sha(path)
    refused = evaluate(*payloads,False,lambda:None,lambda _:None,limits=(999999,10))
    assert refused['outcome']=='UNASSESSABLE_PAIRED_STRETCH_SUPPORT' and 'summaries' not in refused
    assert refused['totals']['changed_11'] and refused['totals']['unmapped_0']
    first = payloads[1]['rows'][0]
    identity = [payloads[0]['views'][v]['identities'][0] for v in prior.VIEWS]
    for key,value in (('recorded_tail_sha256',['changed']*2),('readings',{}),('universal_mapping',[[6,6]])):
        try:
            correspondence(first | {key:value},identity,False)
        except AssertionError:
            pass
        else:
            raise AssertionError(key)
    assert decision([dict(mean=-.1,low=-.2,high=-.03)]*2)=='SHARED_ONE'
    for audit in (False,True):
        receipt = run_once(sources,out,audit,'0'*40)
    assert receipt['status']=='AUDIT_PASS' and receipt['outcome']=='SHARED_CHAIN'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
         checks=['17,676 words','role and tail digest guard','ambiguous path excluded','scoped support refusal',
                 'changed and unmapped dispositions','paired score','actual gzip','complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    # Registration serialization sorts paths. Intake order follows the named roles.
    print(json.dumps(run_once(SOURCES[phase],OUT,audit,freeze)))


if __name__=='__main__':
    main()
