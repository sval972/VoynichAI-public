"""Test whether page spelling context helps locate a masked recorded cut."""
from collections import defaultdict
from hashlib import sha256
from math import exp2, fsum, log, log1p, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1743 as equal

matched = equal.matched
base,page,edits,aligned,encode = equal.base,equal.page,equal.edits,equal.aligned,equal.encode
SOURCE = equal.SOURCE
OUT = 'results/E1746'
REG = 'data/metadata/E1746_registration.json'
PROTOCOL = 'experiments/E1746_MATCHED_MASKED_SPACE_PROTOCOL.md'
CODE = 'tools/E1746.py'
MODELS = ('FRESH','EQUAL','PAGE','COMPANION')


def reverse_cut(first,second):
    if len(first)==len(second):
        return None
    joined = first+second
    return joined[:len(second)],joined[len(second):]


def binary(first,second,audit):
    if audit:
        peak = max(first,second)
        return first-peak-log2(exp2(first-peak)+exp2(second-peak))
    d = first-second
    return min(d,0.)-log1p(exp2(-abs(d)))/log(2)


def component(f,r,w,table,meta,audit):
    item = r | dict(word=w,kind=matched.whole.typed(w,audit))
    raw,novel = matched.familiar.probabilities(f,item,audit)
    p = raw[3]
    c = int(bool(item['kind']))
    if (c,novel) not in table:
        return [log2(p)]*4
    counts,n,mass = table[c,novel]
    hit = any(w in h for h in counts)
    u0,u = meta[c,novel]
    q = equal.rescale(p,u0,u,hit,audit)
    r = [(1-matched.WEIGHT)*p+matched.WEIGHT*mass*h[w]/n for h in counts]
    assert hit or abs(q-r[0])<1e-12 and r[0]==r[1]
    return [log2(x) for x in (p,q,*r)]


def prepare(r,pool,f,audit):
    table,detail,_ = matched.context(r,pool,f,audit)
    rates = {}
    for d in detail:
        if not d['count']:
            continue
        c,n = d['kind'],d['novel']
        all_familiar = not n and d['union_types']==len(f['cells'][r['role']][c]['words'])
        u0 = 1. if all_familiar else d['base_union']/table[c,n][2]
        assert 0<u0<=1 and (u0==1)==all_familiar
        rates[c,n] = u0,(1-matched.WEIGHT)*u0+matched.WEIGHT
    return table,rates


def summaries(groups,seed,audit):
    q = dict(pairs=sum(map(len,groups.values())),groups=len(groups),contrasts={},bits={})
    boot = base.reference_bootstrap if audit else base.bootstrap
    if not groups:
        return q
    for a,name in enumerate(MODELS):
        q['bits'][name] = fsum(fsum(x[a] for x in rs)/len(rs) for rs in groups.values())/len(groups)
    for a,b in ((2,1),(2,3),(2,0),(1,0),(3,1)):
        r = [dict(group=g,glyphs=len(xs),gain_bits=fsum(x[a]-x[b] for x in xs)) for g,xs in sorted(groups.items())]
        t = boot(r,seed)['summary']
        t['negative_groups'] = sum(x['gain_bits'] < -1e-10 for x in r)
        q['contrasts'][MODELS[a]+'-'+MODELS[b]] = t
    return q


def score(rows,fits,seed,audit,budget):
    pool,lines = defaultdict(list),defaultdict(list)
    for r in rows:
        stock = fits[r['fold']]['stock']
        pool[r['group'],r['role'],int(bool(r['kind'])),r['word'] not in stock].append(r)
        lines[r['locus']].append(r)
    panels = {k:defaultdict(list) for k in ('COMPARABLE','AMBIGUOUS','SENSITIVE')}
    cache,ledger = {},[]
    for rs in lines.values():
        budget()
        for a,b in zip(rs[::2],rs[1::2]):
            assert b['i']==a['i']+1 and a['i']%2==1
            actual = a['word'],b['word']
            alternate = reverse_cut(*actual)
            if alternate is None:
                continue
            assert ''.join(actual)==''.join(alternate) and tuple(map(len,actual))==tuple(map(len,alternate))[::-1]
            f = fits[a['fold']]
            keys = [(r['locus'],r['role']) for r in (a,b)]
            for r,key in zip((a,b),keys,strict=True):
                if key not in cache:
                    cache[key] = prepare(r,pool,f,audit)
            if not any(cache[key][0] for key in keys):
                continue
            def get(candidate):
                left,right = [component(f,r,w,*cache[key],audit) for r,w,key in zip((a,b),candidate,keys,strict=True)]
                return [x+y for x,y in zip(left,right,strict=True)]
            given,other = get(actual),get(alternate)
            odds = [x-y for x,y in zip(given,other,strict=True)]
            bits = [binary(x,y,audit) for x,y in zip(given,other,strict=True)]
            ambiguous = abs(odds[0])<=log2(9)+1e-10
            sensitive = ambiguous and max(abs(odds[2]-odds[k]) for k in (1,3))>1e-9
            g = a['group']
            for k,take in zip(panels,(True,ambiguous,sensitive),strict=True):
                if take:
                    panels[k][g].append(bits)
            ledger.append(dict(group=g,locus=a['locus'],index=a['i'],lengths=list(map(len,actual)),
                joined_sha=matched.edits.word_hash(''.join(actual)),ambiguous=ambiguous,sensitive=sensitive,log_odds=odds,bits=bits))
    z = {k:summaries(v,seed+i,audit) for i,(k,v) in enumerate(panels.items())}
    a,h = z['AMBIGUOUS'],z['SENSITIVE']
    return dict(support=a['pairs']>=150 and a['groups']>=15 and h['pairs']>=50 and h['groups']>=10,
                forecasts=z,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        z = score(rows,fits,1746000+100*i,audit,budget)
        views[v] = z | dict(training=training)
        checkpoint(dict(view=v,support=z['support'],comparable=len(z['ledger'])))
    outcome = 'UNASSESSABLE'
    if all(z['support'] for z in views.values()):
        contrasts = [z['forecasts']['AMBIGUOUS']['contrasts'][c] for z in views.values()
                     for c in ('PAGE-EQUAL','PAGE-COMPANION')]
        outcome = 'PAGE_CUT_ADVANTAGE' if all(t['mean']>.02 and t['low']>1e-10 for t in contrasts) else 'UNRESOLVED'
    return dict(outcome=outcome,decision=dict(masked_space=outcome),views=views,source_policy_counts=policy)


def fixture():
    alphabet = aligned.edit.ALPHABET
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in matched.fixture():
        a = row['locus_id'].split('.')[0][-1]=='r'
        words = list(row['tokens'])
        words[1:4] = ['dada','dadada','dain'] if a else ['dadada','dada','qdaiin']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


def qualify():
    matched.qualify()
    equal.qualify()
    assert reverse_cut('dab','edeen')==('dabed','een')
    assert reverse_cut(*reverse_cut('dab','edeen'))==('dab','edeen')
    assert reverse_cut('dab','een') is None
    for a,b in ((-3.,-3.),(-10.,-15.),(-55.,-1.),(-1.,-55.),(-1200.,-1.)):
        for audit in (False,True):
            assert abs(exp2(binary(a,b,audit))+exp2(binary(b,a,audit))-1)<1e-14
        assert abs(binary(a,b,False)-binary(a,b,True))<1e-13
    assert binary(-4.,-6.,False)>binary(-6.,-4.,False)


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
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['outcome']=='PAGE_CUT_ADVANTAGE' and all(z['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['reverse-cut involution','complete cell mass and donor holdout','proper binary score with extreme odds','full page-specific owned cut answer and audit']))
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
