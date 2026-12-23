"""Score and generate complete spellings with shared or role-specific prefixes."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
from math import fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as earlier

base, page, edits, aligned, encode = earlier.base, earlier.page, earlier.edits, earlier.aligned, earlier.encode
matched, SOURCE = earlier.matched, earlier.SOURCE
OUT = 'results/E1842'
REG = 'data/metadata/E1842_registration.json'
PROTOCOL = 'experiments/E1842_COMPLETE_ROLE_SPELLING_PROTOCOL.md'
CODE = 'tools/E1842.py'
LAWS = ('SHARED','SUFFIX','DISTRIBUTED')
CONTRASTS = ((2,1),(2,0),(1,2),(1,0))
PANELS = ('ALL','FINAL','NOVEL_FINAL')
LIMITS = dict(novel_final=.05, cross_role_exact=.003, adjacent_edit=.005)
UNKNOWN = -1
REPLICATES = 19


def uses_role(law, j, length):
    return law == 2 or (law == 1 and j >= length-2)


class Spelling:
    def __init__(self, rows, audit):
        self.alphabet = {s:i for i,s in enumerate(sorted({s for word,_ in rows for s in word}))}
        self.size = len(self.alphabet)+1
        self.events = defaultdict(Counter)
        for raw,role in rows:
            word = self.convert(raw)
            length = len(word)
            for j,s in enumerate(word):
                keys = self.keys(length,j,word[max(0,j-2):j],role)
                if audit:
                    for key in reversed(keys):
                        self.events[key][s] += 1
                else:
                    for key in keys:
                        self.events[key].update((s,))
        self.totals = {k:z.total() for k,z in self.events.items()}
        self.cache = {}

    def convert(self, word):
        return tuple(self.alphabet.get(s, self.size-1) for s in word)

    @staticmethod
    def keys(length, j, previous, role):
        assert len(previous) == min(j,2)
        keys = [(0,), (1,length,j)]
        if j:
            keys.append((2,length,j,previous[-1]))
        if j >= 2:
            keys.append((3,length,j,*previous))
        if role != UNKNOWN:
            keys.append((4,length,j,*previous,role))
        return keys

    def rational(self, length, j, previous, role, sign):
        p = F(1,self.size)
        for k in self.keys(length,j,previous,role):
            if k in self.events:
                prior = 1 if k[0] == 0 else 16 if k[0] == 4 else 8
                p = (self.events[k][sign]+prior*p)/(self.totals[k]+prior)
        return p

    def distribution(self, length, j, previous, role):
        keys = self.keys(length,j,previous,role)
        deepest = next((k for k in reversed(keys) if k in self.events), ())
        cached = self.cache.get(deepest)
        if cached is not None:
            return cached
        p = [1/self.size]*self.size
        for key in keys:
            if key in self.events:
                prior = 1 if key[0] == 0 else 16 if key[0] == 4 else 8
                counts = self.events[key]
                n = self.totals[key]+prior
                p = [(counts[s]+prior*x)/n for s,x in enumerate(p)]
        assert abs(fsum(p)-1)<1e-12 and min(p)>0
        cumulative = tuple(accumulate(p))
        cached = tuple(p), (*cumulative[:-1],1.)
        self.cache[deepest] = cached
        return cached

    def score(self, word, role, audit):
        bits = [0.,0.,0.]
        for j,s in enumerate(word):
            past = word[max(0,j-2):j]
            if audit:
                common, local = (log2(float(self.rational(len(word),j,past,r,s))) for r in (UNKNOWN,role))
            else:
                common, local = (log2(self.distribution(len(word),j,past,r)[0][s]) for r in (UNKNOWN,role))
            for law in range(3):
                bits[law] += local if uses_role(law,j,len(word)) else common
        return bits

    def sample(self, length, role, law, rng):
        word = ()
        for j in range(length):
            r = role if uses_role(law,j,length) else UNKNOWN
            _, cumulative = self.distribution(length,j,word[-2:],r)
            word += (bisect_right(cumulative,rng.random()),)
        return word


def project(entries, audit, budget):
    rows = matched.whole.project(entries,audit,budget)
    literal_folds = defaultdict(set)
    for z in entries.values():
        for w in z['tokens']:
            literal_folds[w].add(z['fold'])
    for r in rows:
        r['role'] = earlier.earlier.ROLES.index(r['role'])
        r['novel'] = literal_folds[r['word']] == {r['fold']}
    return rows


def prepare(rows, entries, ui, audit, budget, checkpoint, label):
    def signs(r):
        return tuple(r['word'] if ui == 0 else entries[r['locus']]['units'][r['i']])
    laws, stock, held_scores = {}, {}, defaultdict(list)
    geometry = [dict(locus=r['locus'], page=r['page'], group=r['group'], fold=r['fold'], role=r['role'],
                     width=len(signs(r)), index=r['i']) for r in rows]
    observed = [None]*len(rows)
    unknown_count = 0
    for held in sorted({r['fold'] for r in rows}):
        budget()
        train = [r for r in rows if r['fold'] != held]
        test = [i for i,r in enumerate(rows) if r['fold'] == held]
        law = Spelling([(signs(r),r['role']) for r in train],audit)
        laws[held] = law
        known = (tuple(w) for z in entries.values() if z['fold'] != held
                 for w in z['tokens' if ui == 0 else 'units'])
        stock[held] = {law.convert(w) for w in known if all(s in law.alphabet for s in w)}
        for n,i in enumerate(test):
            if n%200 == 0:
                budget()
            r = rows[i]
            word = law.convert(signs(r))
            unknown_count += word.count(law.size-1)
            observed[i] = word
            held_scores[r['group']].append((r['role'],r['novel'],law.score(word,r['role'],audit)))
        checkpoint(dict(view=label, fold=held, train=len(train),test=len(test),
                        alphabet=law.size, contexts=len(law.events), stock=len(stock[held])))
    assert all(w is not None for w in observed)
    return geometry,observed,laws,stock,held_scores,unknown_count


def forecast(groups, seed, audit):
    out = {}
    for pi,label in enumerate(PANELS):
        gains = {}
        total = 0
        for g,records in sorted(groups.items()):
            selected = [v for role,novel,v in records if label == 'ALL' or
                        (role == 2 and (label == 'FINAL' or novel))]
            if selected:
                total += len(selected)
                gains[g] = tuple(fsum(a)/len(a) for a in zip(*selected,strict=True))
        z = dict(groups=len(gains),words=total,contrasts={})
        if len(gains) >= 2:
            for i,(a,b) in enumerate(CONTRASTS):
                d = {g:x[a]-x[b] for g,x in gains.items()}
                # Resample the same equal-group target used by the point estimate.
                n = len(d)
                combined = fsum(d.values())
                omissions = [(combined-x)/(n-1) for x in d.values()]
                bootstrap = base.reference_bootstrap if audit else base.bootstrap
                intervals = bootstrap([dict(group=g,glyphs=1,gain_bits=x) for g,x in d.items()],
                                      seed+4*pi+i)['summary']
                row = dict(mean=combined/n, deletion=[min(omissions),max(omissions)],
                           range=[intervals['low'],intervals['high']])
                row['passes'] = min(row['mean'],*row['deletion']) > .025 and row['range'][0] > 0
                z['contrasts'][LAWS[a]+'_'+LAWS[b]] = row
        out[label] = z
    return out


def one_edit(a,b,audit):
    if len(a) == len(b):
        return sum(x!=y for x,y in zip(a,b,strict=True)) == 1
    if len(a) > len(b):
        a,b = b,a
    if len(b) != len(a)+1:
        return False
    if audit:
        return any(a == b[:i]+b[i+1:] for i in range(len(b)))
    k = next((i for i,x in enumerate(a) if x != b[i]),len(a))
    return a[k:] == b[k+1:]


def blocks(geometry):
    by_page = defaultdict(lambda:defaultdict(list))
    for i,r in enumerate(geometry):
        by_page[r['page']][r['locus']].append(i)
    return [(p,[(k,sorted(v,key=lambda i:geometry[i]['index'])) for k,v in ls.items()])
            for p,ls in by_page.items()]


def metrics(geo, ordered, words, stock, audit):
    counts = defaultdict(lambda: [[0,0] for _ in LIMITS])
    for _,lines in ordered:
        final, body = Counter(),Counter()
        totals = counts[geo[lines[0][1][0]]['group']]
        line_copies = line_pairs = 0
        for _,ids in lines:
            f,b = Counter(),Counter()
            for i in ids:
                r,w = geo[i],words[i]
                (f if r['role'] == 2 else b)[w] += 1
                if r['role'] == 2:
                    totals[0][0] += int(w not in stock[r['fold']])
                    totals[0][1] += 1
            if audit:
                line_copies += sum(n*b[w] for w,n in f.items())
                line_pairs += f.total()*b.total()
            else:
                totals[1][0] += sum(n*body[w] for w,n in f.items()) + sum(n*final[w] for w,n in b.items())
                totals[1][1] += f.total()*body.total() + b.total()*final.total()
            final.update(f)
            body.update(b)
            for i,j in zip(ids,ids[1:]):
                assert geo[i]['index']+1 == geo[j]['index']
                totals[2][0] += one_edit(words[i],words[j],audit)
                totals[2][1] += 1
        if audit:
            totals[1][0] += sum(n*body[w] for w,n in final.items())-line_copies
            totals[1][1] += final.total()*body.total()-line_pairs
    out = {}
    for i,name in enumerate(LIMITS):
        ratios = [a/b for z in counts.values() for a,b in [z[i]] if b]
        out[name] = fsum(ratios)/len(ratios) if ratios else None
    return out


def generate(geo,words,laws,stock,audit,budget,checkpoint,label,seed):
    order = blocks(geo)
    observed = metrics(geo,order,words,stock,audit)
    samples = {m:[] for m in LAWS}
    for rep in range(REPLICATES):
        for k,m in enumerate(LAWS):
            rng = Random(seed+rep)
            output = []
            for j,r in enumerate(geo):
                if j%1000 == 0:
                    budget()
                output.append(laws[r['fold']].sample(r['width'],r['role'],k,rng))
            values = metrics(geo,order,output,stock,audit)
            samples[m].append(dict(metrics=values, sha=sha256(encode(output)).hexdigest()))
        checkpoint(dict(view=label, replicate=rep+1))
    summary = {}
    for m,cohorts in samples.items():
        panel = {}
        for name,tol in LIMITS.items():
            values = [c['metrics'][name] for c in cohorts]
            if observed[name] is None:
                assert set(values) == {None}
                panel[name] = dict(passes=False)
                continue
            lo, mid, hi = min(values),median(values),max(values)
            panel[name] = dict(low=lo,median=mid,high=hi,
                passes=lo <= observed[name] <= hi and abs(mid-observed[name]) <= tol)
        summary[m] = panel
    return dict(observed=observed,summary=summary,simulations=samples)


def decision(views):
    if not all(z['support'] for z in views.values()):
        return 'UNASSESSABLE'
    for own,rival in (('DISTRIBUTED','SUFFIX'),('SUFFIX','DISTRIBUTED')):
        def wins(z):
            panel = z['forecast']['NOVEL_FINAL']['contrasts']
            full = z['forecast']['ALL']['contrasts']
            keys = (own+'_'+rival,own+'_SHARED')
            return all(panel[k]['passes'] and full[k]['mean'] >= -.025 for k in keys)
        if all(wins(z) for z in views.values()):
            return own
    return 'OPEN'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    witnesses,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for wi,(witness,entries) in enumerate(witnesses.items()):
        rows = project(entries,audit,budget)
        for ui,mode in enumerate(('EVA','STA1')):
            label = witness+'_'+mode
            seed = 1842000+200*wi+100*ui
            geo,words,laws,stock,held,unknown = prepare(rows,entries,ui,audit,budget,checkpoint,label)
            forecasts = forecast(held,seed,audit)
            s = forecasts['NOVEL_FINAL']
            generation = generate(geo,words,laws,stock,audit,budget,checkpoint,label,seed+40)
            views[label] = dict(forecast=forecasts,generation=generation,unknown_signs=unknown,
                                support=s['groups']>=25 and s['words']>=200)
            del laws,stock,held
    assert len(views) == 4
    win = decision(views)
    adequate = [m for m in LAWS if all(v['passes'] for z in views.values()
                                     for v in z['generation']['summary'][m].values())]
    return dict(outcome='COMPLETE_ROLE_'+win,decision=dict(status=win,joint_generation=adequate),
                views=views,source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        pairs = [(tuple('aaba'),0)]*50+[(tuple('babb'),2)]*50
        law = Spelling(pairs,audit)
        for width in range(1,5):
            for role in (0,2):
                scores = [law.score(word,role,audit) for word in product(range(law.size),repeat=width)]
                assert all(abs(fsum(2**row[k] for row in scores)-1)<1e-12 for k in range(3))
        d = law.score(law.convert(tuple('babb')),2,audit)
        assert d[2]>d[1]>d[0]
        assert one_edit((0,1),(0,2,1),audit) and one_edit((0,1),(1,1),audit)
        assert not one_edit((0,1),(1,1,0),audit) and not one_edit((0,1),(0,1),audit)
        # A shared stem with a stable role-specific suffix favors SUFFIX when
        # incidental early associations in fitting reverse on held data.
        wrong = law.score(law.convert(tuple('aabb')),2,audit)
        assert wrong[1]>wrong[2] and wrong[1]>wrong[0]
        tiny = [dict(page='p',locus=l,group='g',role=r,fold=0,index=i) for l in ('a','b')
                for i,r in ((1,0),(2,2))]
        z = metrics(tiny,blocks(tiny),[(0,0),(0,1),(0,1),(0,1)],{0:{(0,1)}},audit)
        assert z == dict(novel_final=0.,cross_role_exact=.5,adjacent_edit=.5)


def fixture():
    # The shared fixture already supplies 682 ZL and 1,575 IT lines.
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for row,split,folds in earlier.fixture():
        words = list(row['tokens'])
        if len(words) < 10:
            extra = [words[j%(len(words)-1)+1] for j in range(10-len(words))]
            words[2:2] = extra
        for i in range(1,len(words)):
            seed = int.from_bytes(sha256(encode([row['source'],row['locus_id'],i])).digest()[:2],'big')
            n = seed%7+2
            addition = ''.join(alphabet[(seed//(k+1)+i)%len(alphabet)] for k in range(n))
            words[i] = words[i] if seed%3 == 0 else addition
        units = [['A'+codes[alphabet.index(c)] for c in word] for word in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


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
        assert len(r['views'])==4
        for name,p in r['views'].items():
            assert p['forecast']['ALL']['words']>=(5000 if name.startswith('ZL') else 12676)
            assert len(p['generation']['simulations']['SHARED'])==REPLICATES
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive normalized short-word laws','friendly held role and suffix cases','independent score and generated metrics','both full-size invented phases']))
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
