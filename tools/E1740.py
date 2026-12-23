"""Predict complete unfamiliar spellings from matched local innovation laws."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1719 as familiar

whole,swap,prior = familiar.whole,familiar.swap,familiar.prior
base,page,edits,aligned,encode = familiar.base,familiar.page,familiar.edits,familiar.aligned,familiar.encode
SOURCE = familiar.SOURCE
OUT = 'results/E1740'
REG = 'data/metadata/E1740_registration.json'
PROTOCOL = 'experiments/E1740_LOCAL_INNOVATION_COMPLETE_WORD_PROTOCOL.md'
CODE = 'tools/E1740.py'
MODES = ('BASE','EDIT','SPLICE')
RATE = .10


@lru_cache(maxsize=65536)
def run_class(word,audit):
    return int(bool(whole.typed(word,audit)))


def supports(donors,stock,past,audit):
    pairs = defaultdict(list)
    for w in donors:
        pairs[len(w)].append(w)
    if audit:
        splice = {a[:cut]+b[cut:] for a in donors for b in donors if a!=b and len(a)==len(b)
                  for cut in range(2,len(a)-1)}
    else:
        splice = {a[:cut]+b[cut:] for n,rs in pairs.items() for a,b in permutations(rs,2)
                  for cut in range(2,n-1)}
    splice = splice.difference(stock,past)
    if not splice:
        return ({0:set(),1:set()},{0:set(),1:set()})
    if audit:
        edit = set()
        for w in donors:
            for j in range(1,len(w)-1):
                for c in whole.ALPHABET:
                    if c!=w[j]:
                        x = list(w)
                        x[j] = c
                        word = ''.join(x)
                        if word not in stock and word not in past:
                            edit.add(word)
    else:
        edit = {w[:j]+c+w[j+1:] for w in donors for j in range(1,len(w)-1) for c in whole.ALPHABET if c!=w[j]}
        edit = edit.difference(stock,past)
    result = [{0:set(),1:set()} for _ in range(2)]
    for table,words in zip(result,(edit,splice),strict=True):
        for w in words:
            table[run_class(w,audit)].add(w)
    return tuple(result)


def fresh_weight(p,mass,word,support):
    return (1-RATE)*p+(RATE*mass/len(support) if word in support else 0.)


def fit(rows,audit,budget):
    eta,nested = whole.fit_eta(rows,audit,budget)
    specs = {r:swap.initialize(s) for r,s in whole.word_model(rows,audit,True).items()}
    typed = [r | {'k':r['kind'][1]} for r in rows if r['kind']]
    clock,_ = swap.transfer.reuse.clock(typed,audit)
    stock = sorted({r['word']:r['kind'] for r in rows}.items())
    cells = {r:familiar.fit_cells(s,clock,stock,audit) for r,s in specs.items()}
    pi = familiar.calibration(rows,specs,eta,audit,budget)
    return dict(base=specs,eta=eta,clock=clock,cells=cells,calibration=pi,stock={w for w,_ in stock}),dict(eta=eta,nested=nested,clock=clock)


def summarize(groups,seed,audit):
    out = {}
    if not groups:
        return out
    boot = base.reference_bootstrap if audit else base.bootstrap
    for a,b in ((1,0),(2,0),(1,2),(2,1)):
        q = [dict(group=g,glyphs=len(rows),gain_bits=fsum(v[a]-v[b] for v in rows)) for g,rows in sorted(groups.items())]
        out[MODES[a]+'-'+MODES[b]] = boot(q,seed)['summary']
    return out


def score(rows,fits,seed,audit,budget):
    past,counts,recent = Counter(),defaultdict(Counter),defaultdict(list)
    panels = {k:defaultdict(list) for k in ('FULL','STRICT_NOVEL','ACTIVE_NOVEL')}
    coverage,ledger = Counter(),[]
    for i,r in enumerate(rows):
        if i%100==0:
            budget()
        p,role,w = (r[k] for k in ('page','role','word'))
        f = fits[r['fold']]
        c = int(bool(r['kind']))
        raw,novel = familiar.probabilities(f,r,audit)
        novel_now = novel and w not in counts[p]
        a,b = supports(recent[p],f['stock'],counts[p],audit)
        active = {k:bool(a[k] and b[k]) for k in (0,1)}
        mass = {k:f['cells'][role][k]['class_mass']*f['calibration'][role][k]['unseen'] for k in (0,1)}
        eta = f['eta'] if past[p] else 0.
        copy = eta*counts[p][w]/past[p] if past[p] else 0.
        q = [raw[3]]*3
        if novel and active[c]:
            q[1:] = [fresh_weight(raw[3],mass[c],w,t[c]) for t in (a,b)]
        bits = [log2((1-eta)*x+copy) for x in q]
        panels['FULL'][r['group']].append(bits)
        if novel_now:
            panels['STRICT_NOVEL'][r['group']].append(bits)
            if active[c]:
                panels['ACTIVE_NOVEL'][r['group']].append(bits)
                category = ('BOTH' if w in a[c] and w in b[c] else 'EDIT_ONLY' if w in a[c]
                            else 'SPLICE_ONLY' if w in b[c] else 'NEITHER')
            else:
                category = 'INACTIVE'
            coverage[category] += 1
        ledger.append(dict(locus=r['locus'],index=r['i'],group=r['group'],word_sha=edits.word_hash(w),
                           donor_sha=[edits.word_hash(d) for d in recent[p]],bits=bits,strict_novel=novel_now,
                           active=active[c],innovation_reserve=(1-eta)*RATE*fsum(mass[k] for k in active if active[k]),
                           supports=[[len(t[k]) for k in (0,1)] for t in (a,b)],
                           hits=[w in a[c],w in b[c]]))
        if w in recent[p]:
            recent[p].remove(w)
        recent[p].append(w)
        if len(recent[p])>4:
            del recent[p][0]
        past[p] += 1
        counts[p][w] += 1
    result = {}
    for j,(k,g) in enumerate(panels.items()):
        n = sum(map(len,g.values()))
        result[k] = dict(words=n,groups=len(g),contrasts=summarize(g,seed+j,audit))
    return result,ledger,dict(coverage)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = whole.project(recs,audit,budget)
        fits,training = {},{}
        for j in sorted({r['fold'] for r in rows}):
            budget()
            build = [r for r in rows if r['fold']!=j]
            assert not ({r['group'] for r in build}&{r['group'] for r in rows if r['fold']==j})
            fits[j],training[str(j)] = fit(build,audit,budget)
        forecasts,ledger,coverage = score(rows,fits,1740000+100*i,audit,budget)
        s,a = forecasts['STRICT_NOVEL'],forecasts['ACTIVE_NOVEL']
        supported = s['words']>=150 and s['groups']>=20 and a['words']>=60 and a['groups']>=12
        views[v] = dict(support=supported,forecasts=forecasts,coverage=coverage,ledger=ledger,training=training,
                        mean_reserved_mass=fsum(x['innovation_reserve'] for x in ledger)/len(ledger))
        checkpoint(dict(view=v,support=supported,words=len(rows)))
    supported = all(z['support'] for z in views.values())
    winners = [m for m,b in (('EDIT','SPLICE'),('SPLICE','EDIT')) if supported and all(
        all(q['mean']>.02 and q['low']>1e-10 for q in (z['forecasts']['STRICT_NOVEL']['contrasts'][m+'-BASE'],
                    z['forecasts']['STRICT_NOVEL']['contrasts'][m+'-'+b])) for z in views.values())]
    status = winners[0]+'_ADVANTAGE' if winners else 'UNRESOLVED' if supported else 'UNASSESSABLE'
    return dict(outcome=status,decision=dict(novel=status),views=views,source_policy_counts=policy)


def qualify():
    donors = ['abccde','xyffzg']
    for audit in (False,True):
        a,b = supports(donors,set(),set(donors),audit)
        assert 'abbcde' in a[0] and 'abbcde' not in b[0]
        assert 'abcfzg' in b[0] and 'abcfzg' not in a[0]
        assert not (set(donors) & (a[0]|b[0]|a[1]|b[1]))
        x,y = supports(donors,{'abbcde'},{*donors,'abcfzg'},audit)
        assert 'abbcde' not in x[0] and 'abcfzg' not in y[0]
    assert supports(donors,set(),set(),False)==supports(donors,set(),set(),True)
    raw = {'one':.01,'two':.04,'three':.15}
    for proposed in ({'one'},{'two','three'},{'one','two','three'}):
        assert abs(fsum(fresh_weight(p,.2,w,proposed) for w,p in raw.items())-.2)<1e-15


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in whole.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(z['forecasts']['ACTIVE_NOVEL']['words']>0 and z['mean_reserved_mass']>0 for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['distinct edit and splice candidates','excluded stock and observed history','exact matched mass',
                'full off-fold normalized word forecasts and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
