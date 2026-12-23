"""Compare sign-pair affinity with destination frequency at equal edit support."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1688 as coverage

page,base,edits,encode,prior = coverage.page,coverage.base,coverage.edits,coverage.encode,coverage.prior
SOURCE = coverage.SOURCE
OUT = 'results/E1690'
REG = 'data/metadata/E1690_registration.json'
PROTOCOL = 'experiments/E1690_MATCHED_EDIT_PAIR_AFFINITY_PROTOCOL.md'
CODE = 'tools/E1690.py'
LAWS = ('NO_EDIT','UNIFORM','FREQ','PAIR')
ALPHABET = prior.model.ALPHABET
R = page.PRIOR


def edge_counts(types,audit,budget):
    counts = Counter()
    if audit:
        for w in sorted(types):
            budget()
            for i in range(1,len(w)-1):
                for char in ALPHABET:
                    if char>w[i] and w[:i]+char+w[i+1:] in types:
                        counts[w[i],char] += 1
    else:
        buckets = defaultdict(set)
        for w in types:
            budget()
            for i in range(1,len(w)-1):
                buckets[i,w[:i]+w[i+1:]].add(w[i])
        for chars in buckets.values():
            counts.update(combinations(sorted(chars),2))
    return counts


class Transitions:
    def __init__(self,rows,audit,budget):
        self.audit = audit
        self.frequency = Counter()
        for row in rows:
            word = row['word']
            self.frequency.update((row['role'],len(word),i,word[i]) for i in range(1,len(word)-1))
        self.edges = edge_counts({r['word'] for r in rows},audit,budget)
        self.incidence = Counter()
        for (s,t),n in self.edges.items():
            self.incidence[s] += n
            self.incidence[t] += n
        self.total = self.incidence.total()
        self.cache = {}

    def weights(self,law,role,length,i,source):
        key = law,role,length,i,source
        if key not in self.cache:
            chars = [c for c in ALPHABET if c!=source]
            weights = []
            for c in chars:
                w = 1+self.frequency[role,length,i,c] if law>1 else 1
                if law==3 and self.total:
                    pair = tuple(sorted((c,source)))
                    expected = self.incidence[c]*self.incidence[source]/(self.total-1)
                    w *= (2+self.edges[pair])/(2+expected)
                weights.append(w)
            mass = fsum(weights)
            bounds = page.generation.cumulative(weights)
            self.cache[key] = chars,dict(zip(chars,(w/mass for w in weights),strict=True)),bounds
        return self.cache[key]

    def receipt(self):
        rows = [[list(k),v] for k,v in sorted(self.frequency.items())]
        return dict(edges=[[list(k),v] for k,v in sorted(self.edges.items())],
                    endpoint_counts=sorted(self.incidence.items()),frequency_hash=sha256(encode(rows)).hexdigest())


class Editor:
    def __init__(self,stock,transition):
        self.stock,self.transition = stock,transition
        self.signs = defaultdict(set)
        for w in stock:
            for i in range(1,len(w)-1):
                self.signs[i,w[:i]+w[i+1:]].add(w[i])
        self.observed_masses = {}

    def possible(self,word):
        moves = (len(word)-2)*(len(ALPHABET)-1)
        if len(self.stock)<moves:
            return True
        return any(len(self.signs.get((i,word[:i]+word[i+1:]),set())-{word[i]})<len(ALPHABET)-1
                   for i in range(1,len(word)-1))

    def novel_mass(self,role,word):
        key = role,word
        if key not in self.observed_masses:
            values = []
            for law in range(1,4):
                masses = []
                for i in range(1,len(word)-1):
                    _,p,_ = self.transition.weights(law,role,len(word),i,word[i])
                    if self.transition.audit:
                        permitted = [c for c in p if word[:i]+c+word[i+1:] not in self.stock]
                    else:
                        known = self.signs.get((i,word[:i]+word[i+1:]),())
                        permitted = sorted(p.keys()-set(known))
                    masses.append(fsum(p[c] for c in permitted))
                values.append(fsum(masses)/(len(word)-2))
            assert all(0<x<=1+1e-12 for x in values)
            self.observed_masses[key] = values
        return self.observed_masses[key]

    def forecast(self,word,role,history):
        eligible = [(w,n) for w,n in sorted(history.items()) if self.possible(w)]
        probabilities = [[],[],[]]
        paths = 0
        for donor,n in eligible:
            changes = [i for i,(a,b) in enumerate(zip(word,donor,strict=True)) if a!=b]
            if len(changes)!=1:
                continue
            i, = changes
            assert 0<i<len(word)-1 and word not in self.stock
            masses = self.novel_mass(role,donor)
            for law in range(1,4):
                _,p,_ = self.transition.weights(law,role,len(word),i,donor[i])
                probabilities[law-1].append(n*p[word[i]]/((len(word)-2)*masses[law-1]))
            paths += n
        total = sum(n for _,n in eligible)
        values = [fsum(x)/total if total else 0. for x in probabilities]
        assert all(0<=x<=1+1e-12 for x in values)
        return total,paths,values

    def draw(self,donor,role,law,rng,budget):
        for j in range(65536):
            if j%1024==1023:
                budget()
            i = 1+rng.randrange(len(donor)-2)
            chars,_,bounds = self.transition.weights(law,role,len(donor),i,donor[i])
            c = chars[page.generation.ticket(bounds,rng.random()*bounds[-1],self.transition.audit)]
            word = donor[:i]+c+donor[i+1:]
            if word not in self.stock:
                return word
        raise RuntimeError('EDIT_DRAW_SAFETY_STOP')


def fit_view(rows,identities,tables,stocks,queries,audit,budget):
    fits,transitions,receipts = {},{},{}
    for f in sorted(tables):
        events,receipt = coverage.inner_events(rows,identities,f,audit,budget)
        fits[f] = coverage.fitted(events,audit)
        transitions[f] = Transitions([r for r in rows if r['fold']!=f],audit,budget)
        receipts[str(f)] = dict(calibration=receipt,transition=transitions[f].receipt())
    samplers = {f:page.generation.Sampler(t,audit) for f,t in tables.items()}
    editors,slots = {},{}
    for _,r,key in queries:
        f,shape,role = key[0],key[1:],r['role']
        slot = role,key
        if key not in editors:
            editors[key] = Editor(stocks[key].words,transitions[f])
        if slot not in slots:
            q = coverage.spelling.Spelling(role,key,stocks[key],tables[f],samplers[f],audit,budget)
            theta,_ = coverage.lookups(fits[f],role,shape,0)
            slots[slot] = q,theta
    return slots,editors,receipts


def support_of(queries,audit,budget):
    histories = defaultdict(Counter)
    strict_groups,hit_groups = set(),set()
    strict_words,hit_words = 0,0
    for w,r,key in queries:
        budget()
        history = histories[page.history_key(r,key)]
        if r['novel'] and not history[w]:
            strict_words += 1
            strict_groups.add(r['group'])
            if page.hits(w,history,audit):
                hit_words += 1
                hit_groups.add(r['group'])
        history[w] += 1
    return dict(strict_words=strict_words,strict_groups=len(strict_groups),
                edit_hits=hit_words,edit_hit_groups=len(hit_groups))


def score(queries,slots,editors,audit,index,budget,support):
    histories = defaultdict(Counter)
    novel_counts = Counter()
    groups = defaultdict(list)
    rows = []
    for word,r,key in queries:
        budget()
        role,y = r['role'],r['novel']
        q,theta = slots[role,key]
        hkey = page.history_key(r,key)
        history = histories[hkey]
        n,repeat,h = history.total(),history[word],novel_counts[hkey]
        p = coverage.mixed(float(q.probability(word)),1-q.known,theta,y,n,repeat)
        membership = (R*theta+h)/(R+n)
        eligible,paths,proposal = editors[key].forecast(word,role,history) if y else (0,0,[0.,0.,0.])
        share = n/(R+n) if eligible else 0.
        scores = [log2(p)]+[log2((1-share)*p+share*membership*d) for d in proposal]
        strict = y and not repeat
        groups[r['group']].append((strict,scores))
        rows.append([r['locus'],r['position'],r['group'],r['word_sha256'],strict,y,n,h,eligible,paths,proposal,scores])
        history[word] += 1
        novel_counts[hkey] += int(y)
    assert sum(r[4] and r[9]>0 for r in rows)==support['edit_hits']
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for j,c in enumerate(('ALL','STRICT')):
        result = {}
        for a,b in combinations(range(4),2):
            detail = []
            for g,data in sorted(groups.items()):
                gains = [s[a]-s[b] for strict,s in data if c=='ALL' or strict]
                if gains:
                    detail.append(dict(group=g,glyphs=len(gains),gain_bits=fsum(gains)))
            report = boot(detail,1690000+2*index+j)
            report['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in detail)
            result[LAWS[a]+'-'+LAWS[b]] = report
        comparisons[c] = result
    return dict(scored=rows,contrasts=comparisons,
        slots=[[role,list(k),theta,1-q.known] for (role,k),(q,theta) in sorted(slots.items())])


def generate(frame,slots,editors,law,membership_rng,spelling_rng,budget):
    histories = defaultdict(lambda:([],[],[]))
    words,flags = [],bytearray()
    for i,(role,key,folio) in enumerate(frame):
        if i%1024==0:
            budget()
        q,theta = slots[role,key]
        all_words,familiar,novel = histories[folio,key[1:]]
        n = len(all_words)
        y = membership_rng.random()<(R*theta+len(novel))/(R+n)
        branch = novel if y else familiar
        legal = []
        if y and law and n and spelling_rng.randrange(R+n)>=R:
            editor = editors[key]
            legal = [w for w in all_words if editor.possible(w)]
        if legal:
            word = editor.draw(spelling_rng.choice(legal),role,law,spelling_rng,budget)
        else:
            fresh = R*(theta if y else 1-theta)
            if branch and spelling_rng.random()*(fresh+len(branch))>=fresh:
                word = spelling_rng.choice(branch)
            else:
                word = q.conditional_draw(not y,spelling_rng,budget)
        assert y==(word not in q.stock.words)
        branch.append(word)
        all_words.append(word)
        words.append(word)
        flags.append(int(y))
    return words,sha256(flags).hexdigest()


def panel(queries,slots,editors,stocks,index,budget,checkpoint):
    layout,opportunities = page.generation.plan(queries)
    actual = [w for w,_,_ in queries]
    frame = [(r['role'],key,r['page']) for _,r,key in queries]
    shape_frame = [(role,key) for role,key,_ in frame]
    stock = {k:((),s.words) for k,s in stocks.items()}
    counts,observed = page.generation.panel(actual,layout,shape_frame,stock)
    models,membership_hashes = {},{}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            m_seed = 1690100+10000*index+rep
            seed = 1690200+10000*index+100*i+rep
            drawn,m_hash = generate(frame,slots,editors,i,Random(m_seed),Random(seed),budget)
            assert membership_hashes.setdefault(rep,m_hash)==m_hash
            details,rates = page.generation.panel(drawn,layout,shape_frame,stock)
            rows.append(dict(seed=seed,membership_seed=m_seed,membership_hash=m_hash,
                             hash=sha256(encode(drawn)).hexdigest(),details=details,rates=rates))
            if rep%10==9 or rep==page.REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=rows[-1]['hash']))
        summary = {}
        for j,m in enumerate(page.METRICS):
            vals = [r['rates'][j] for r in rows]
            o,mean = observed[j],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
    return dict(opportunities=opportunities,observed=observed,observed_group_counts=counts,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views,prepared = {},{}
    for v in edits.VIEWS:
        rows,identities,coverage_report = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==coverage.setup.owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        support = support_of(queries,audit,budget)
        views[v] = dict(support=support,identities=identities,coverage=coverage_report,rejected=rejected,stocks=roster)
        prepared[v] = rows,identities,queries,tables,stocks
        checkpoint(dict(view=v,support=support))
    limits = dict(strict_words=50,strict_groups=12,edit_hits=30,edit_hit_groups=10)
    if any(any(v['support'][k]<n for k,n in limits.items()) for v in views.values()):
        return dict(outcome='UNASSESSABLE_EDIT_AFFINITY',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        rows,identities,queries,tables,stocks = prepared[v]
        slots,editors,fits = fit_view(rows,identities,tables,stocks,queries,audit,budget)
        views[v].update(score(queries,slots,editors,audit,i,budget,views[v]['support']),fits=fits)
        views[v]['panel'] = panel(queries,slots,editors,stocks,i,budget,checkpoint)
    def beats(rival):
        k = rival+'-PAIR'
        return all(r['mean']<-.02 and r['high']<-1e-10 for r in
                   (v['contrasts']['STRICT'][k]['summary'] for v in views.values()))
    decision = {k:beats(k) for k in LAWS[:-1]}
    joint = {law:all(v['panel']['models'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome='PAIR_AFFINITY_WINS' if all(decision.values()) else 'UNRESOLVED_EDIT_AFFINITY',
                pair_over=decision,joint=joint,views=views,source_policy_counts=policy)


def qualify():
    words = {'aaobd','aaabd','aaebd','aoobd','aeobd'}
    ref = edge_counts(words,True,lambda:None)
    assert edge_counts(words,False,lambda:None)==ref
    assert ref==Counter({('a','e'):2,('a','o'):2,('e','o'):2})
    rows = [dict(role='BODY',word=w) for w in sorted(words)]
    for audit in (False,True):
        model = Transitions(rows,audit,lambda:None)
        known = frozenset({'aaobd','aaebd'})
        editor = Editor(known,model)
        donor = 'aaobd'
        candidates = {donor[:i]+c+donor[i+1:] for i in range(1,len(donor)-1)
                      for c in ALPHABET if c!=donor[i]}-known
        probabilities = [editor.forecast(w,'BODY',Counter({donor:1}))[2] for w in sorted(candidates)]
        assert all(abs(fsum(vals)-1)<1e-12 for vals in zip(*probabilities,strict=True))
        assert model.weights(2,'BODY',5,2,'o')[1]['e']>model.weights(2,'BODY',5,2,'o')[1]['y']
        assert model.weights(3,'BODY',5,2,'o')[1]['e']>model.weights(2,'BODY',5,2,'o')[1]['e']
        for law in range(1,4):
            assert editor.draw(donor,'BODY',law,Random(42),lambda:None) in candidates
    assert len(coverage.setup.layout_metadata())==2


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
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
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in coverage.setup.owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['distinct typed-edge graph','frequency versus pair affinity','exact unseen donor support',
                'normalized proposal and common generated membership','native metadata loader',
                '17,676 full-size rows and 392 assignments','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
