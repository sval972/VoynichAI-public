"""Compare mixed spelling at width- and novelty-matched recorded junctions."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1851 as marked, E1870 as spelling

base,encode,edges = marked.base,marked.encode,marked.edges
SOURCE,CATEGORIES = marked.SOURCE,marked.CATEGORIES
OUT = 'results/E1882'
REG = 'data/metadata/E1882_registration.json'
PROTOCOL = 'experiments/E1882_MARKED_JUNCTION_MIXED_SPELLING_PROTOCOL.md'
CODE = 'tools/E1882.py'
MODES = ('NOVEL_MATCH','WIDTH_ONLY')
NAMES = spelling.NAMES
def fixture():
    raw,pages = [],defaultdict(set)
    for row,split,folds in spelling.fixture():
        raw.append(row)
        p,_ = edges.links.ordinal(row['locus_id'])
        pages[row['source'],p].add(row['locus_id'])
    remap = {}
    for (source,p),loci in pages.items():
        for i,locus in enumerate(sorted(loci,key=lambda x:edges.links.ordinal(x)[1]),1):
            remap[source,locus] = (f'{p}.{i}',i)
    records,strict = [],defaultdict(dict)
    for row in raw:
        source = row['source']
        locus,i = remap[source,row['locus_id']]
        row = row|dict(locus_id=locus,source_line_start=i,source_line_end=i)
        records.append(row)
        if row['view'].endswith('|strict-v1'):
            strict[source+'_EVA'][locus] = row
    rosters = []
    for v in edges.convert.VIEWS:
        roster = []
        rows = strict[v]
        for locus,r in sorted(rows.items()):
            p,i = edges.links.ordinal(locus)
            nxt = f'{p}.{i+1}'
            marked = nxt in rows and i%3==0
            reason = 'no_eligible_consecutive_next' if nxt not in rows else 'paragraph_boundary' if marked else None
            roster.append(dict(locus=locus,page=p,group=r['folio_group'],next_locus=nxt if nxt in rows else None,
                               eligible=reason is None,reason=reason))
        rosters.append(encode(roster))
    return (b''.join(map(encode,records)),*rosters),split,folds


def fit_scores(lines,audit,budget,checkpoint,view):
    rows = spelling.spelling.project(lines,audit,budget)
    forecasts,training = {},{}
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold']!=held]
        test = [r for r in rows if r['fold']==held]
        assert not ({r['group'] for r in train}&{r['group'] for r in test})
        tuned = spelling.tune(train,audit,budget)
        law = spelling.mix.MixtureLaw(train,audit)
        for i,r in enumerate(test):
            if i%250==0:
                budget()
            b,*parts = law.probabilities(r['word'])
            gains = [log2(spelling.fused.mix(b,p,t['weight'])/b) for p,t in zip(parts,tuned,strict=True)]
            z = lines[r['locus']]
            key = r['locus'],r['i']
            assert key not in forecasts
            forecasts[key] = (len(r['word']),len(z['units'][r['i']]),r['novel']),gains
        training[str(held)] = dict(fit=len(train),query=len(test),tuning=tuned)
        checkpoint(dict(view=view,fold=held,fit=len(train),query=len(test),weights=[z['weight'] for z in tuned]))
    return forecasts,training


def score_page(p,forecasts,novel_match,audit):
    body = defaultdict(list)
    for locus,indices in p['lines'].items():
        # The page's stored tail indices keep all positions after the first actual word.
        for j in range(1,len(indices)):
            shape,gain = forecasts[locus,j]
            body[shape if novel_match else shape[:2]].append((locus,gain))
    values = {k:[] for k in CATEGORIES}
    unmatched = Counter()
    for earlier,_,label in p['edges']:
        i = len(p['lines'][earlier])
        shape,final = forecasts[earlier,i]
        candidates = body.get(shape if novel_match else shape[:2],())
        if audit:
            same = [gain for locus,gain in candidates if locus==earlier]
            count = len(candidates)-len(same)
            total = [fsum(z[j] for _,z in candidates)-fsum(z[j] for z in same) for j in range(len(NAMES))]
        else:
            others = [gain for locus,gain in candidates if locus!=earlier]
            count = len(others)
            total = [fsum(z[j] for z in others) for j in range(len(NAMES))]
        if not count:
            unmatched[label] += 1
            continue
        body_mean = [v/count for v in total]
        values[label].append(dict(locus=earlier,shape=shape,candidates=count,
                                  residual=[a-b for a,b in zip(final,body_mean,strict=True)]))
    return values,unmatched


def summarize(pages,seed,audit):
    ledger = defaultdict(list)
    unmatched,raw,used,dropped = Counter(),Counter(),Counter(),Counter()
    varied = 0
    for g,p,z,miss in pages:
        unmatched.update(miss)
        raw.update({k:len(z[k])+miss[k] for k in CATEGORIES})
        if not all(z.values()):
            dropped.update({k:len(z[k]) for k in CATEGORIES})
            continue
        means = {}
        for k,rows in z.items():
            used[k] += len(rows)
            means[k] = [fsum(v)/len(v) for v in zip(*(r['residual'] for r in rows),strict=True)]
        varied += sum(abs(row['residual'][2])>1e-12 for row in z['MARKED'])
        ledger[g].append(dict(page=p,means=means,links=z))
    support = len(ledger)>=8 and min(used[k] for k in CATEGORIES)>=12 and varied>=8
    out = dict(groups=len(ledger),pages=sum(map(len,ledger.values())),support=support,status='UNASSESSABLE',
               counts=dict(raw=dict(raw),unmatched=dict(unmatched),matched=dict(used),dropped=dict(dropped),
                           informative_marked=varied),ledger=ledger)
    if len(ledger)<2:
        return out
    panels = {}
    for i,m in enumerate(NAMES):
        means = {k:{g:fsum(r['means'][k][i] for r in z)/len(z) for g,z in ledger.items()} for k in CATEGORIES}
        means['DIFFERENCE'] = {g:means['MARKED'][g]-a for g,a in means['ORDINARY'].items()}
        panels[m] = {k:spelling.effects.effect(z,seed+3*i+j,audit)[0] for j,(k,z) in enumerate(means.items())}
    out['panels'] = panels
    if support:
        x = panels['MIX']['DIFFERENCE']
        out['status'] = 'OPEN'
        if max(x['mean'],*x['deletion'])<-.10 and x['range'][1]<0:
            out['status'] = 'ORDINARY'
        elif min(x['mean'],*x['deletion'])>.10 and x['range'][0]>0:
            out['status'] = 'MARKED'
        elif max(abs(x['mean']),*map(abs,x['deletion']),*map(abs,x['range']))<=.10:
            out['status'] = 'SMALL'
    return out


def evaluate(raw,zl,it,split,folds,audit,budget,checkpoint,owned):
    records,policy = edges.convert.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,roster) in enumerate(zip(edges.convert.VIEWS,(zl,it),strict=True)):
        assert owned or sum(r['eligible'] for r in roster)==edges.links.EDGE_COUNTS[v]
        lines = records[v]
        pages,identity,table = edges.prepare(lines,roster,split,budget)
        forecasts,training = fit_scores(lines,audit,budget,checkpoint,v)
        for j,m in enumerate(MODES):
            items = []
            for p,x in sorted(pages.items()):
                budget()
                if x['edges']:
                    items.append((x['group'],p,*score_page(x,forecasts,m=='NOVEL_MATCH',audit)))
            z = summarize(items,1882000+100*i+10*j,audit)
            views[v+'_'+m] = z|dict(training=training,identity_sha=sha256(encode(identity)).hexdigest(),
                        edge_dispositions=dict(Counter(r['disposition'] for r in table.values())))
            checkpoint(dict(view=v,panel=m,groups=z['groups'],pages=z['pages'],status=z['status']))
    states = {views[v+'_NOVEL_MATCH']['status'] for v in edges.convert.VIEWS}
    outcome = 'UNASSESSABLE' if 'UNASSESSABLE' in states else next(iter(states)) if len(states)==1 else 'OPEN'
    return dict(outcome='JUNCTION_MIXED_'+outcome,decision=dict(status=outcome),views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        p = dict(lines={n:[0,1] for n in ('a','b','c')},edges=[('a','b','MARKED')])
        def row(novel,score):
            return (2,1,novel),[score]*3
        f = {('a',1):row(True,100),('a',2):row(True,.9),
             ('b',1):row(False,10),('c',1):row(True,.2)}
        z,m = score_page(p,f,True,audit)
        assert not m and z['MARKED'][0]['candidates']==1
        assert abs(z['MARKED'][0]['residual'][2]-.7)<1e-12
        z,_ = score_page(p,f,False,audit)
        assert z['MARKED'][0]['candidates']==2
        items = [(str(i),str(i),{'ORDINARY':[dict(residual=[.4]*3)]*2,'MARKED':[dict(residual=[.1]*3)]*2},Counter())
                 for i in range(9)]
        assert summarize(items,1882000,audit)['status']=='ORDINARY'


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,edges.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for j,(path,h) in enumerate(sources.items()):
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='DERIVED_TRAIN')))
                journal.flush()
                consumed.append(path)
                inputs.append(edges.links.read_archive(path,h,j==0))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return edges.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    inputs,split,folds = fixture()
    sources = {}
    for j,raw in enumerate(inputs):
        path = f'{out}/invented_{j}.json.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        sources[path] = base.sha(path)
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['support'] and all(z['counts']['matched'].get(k) for k in CATEGORIES)
               for z in r['views'].values())
    assert all(sum(t['query'] for t in z['training'].values())>5000 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact width and novelty matching and target exclusion','edge roles and direction controls',
                'same-page weighting and both full invented phases']))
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
    role = edges.frame.prior.previous
    print(json.dumps(run_once(SOURCE,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],OUT,audit,freeze)))


if __name__=='__main__':
    main()
