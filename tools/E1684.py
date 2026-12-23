"""Test exact page recurrence after externally fitting stock coverage."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E1683 as page, E1674 as coverage

base,edits,model,encode = page.base,page.edits,page.model,page.encode
prior,owned_source,generation = page.prior,page.owned_source,page.generation
OUT = 'results/E1684'
REG = 'data/metadata/E1684_registration.json'
PROTOCOL = 'experiments/E1684_COMMON_NOVELTY_GATE_PROTOCOL.md'
CODE = 'tools/E1684.py'
LAWS = ('Q','COPY','GATE','GATECOPY')


def count_fitting_folds(rows,audit):
    if audit:
        frequency = Counter(r['word'] for r in rows)
        within = Counter((r['word'],r['fold']) for r in rows)
    else:
        folds = defaultdict(set)
        for row in rows:
            folds[row['word']].add(row['fold'])
    counts = defaultdict(lambda:[0,0])
    for r in rows:
        word,fold,role = r['word'],r['fold'],r['role']
        confined = within[word,fold]==frequency[word] if audit else len(folds[word])==1
        shape = model.shape(word)
        for key in ((),(role,shape[0]),(role,*shape)):
            bucket = counts[key]
            bucket[0] += 1
            bucket[1] += confined
    return dict(counts)


def fold_novel(counts,role,shape):
    n,k = counts[()]
    p = Fraction(k+1,n+2)
    for key in ((role,shape[0]),(role,*shape)):
        n,k = counts.get(key,(0,0))
        p = (k+8*p)/(n+8)
    assert 0<p<1
    return p


class Spelling:
    def __init__(self,role,key,stock,table,sampler,audit,budget):
        self.role,self.shape = role,key[1:]
        self.stock,self.table,self.sampler,self.audit = stock,table,sampler,audit
        self.words = tuple(sorted(stock.words))
        self.cache = {}
        values = []
        for i,word in enumerate(self.words):
            if i%128==0:
                budget()
            values.append(self.probability(word))
        self.known = owned_source.total(values,audit)
        assert 0<self.known<1
        self.bounds = generation.cumulative(map(float,values))
        assert abs(self.bounds[-1]-self.known)<1e-10

    def probability(self,word):
        if word not in self.cache:
            q = model.baseline(self.role,word,self.table,self.audit)
            p,_ = self.stock.probabilities(word)
            self.cache[word] = (1-model.ACTIVE)*q+model.ACTIVE*p['SPLICE']
        return self.cache[word]

    def draw(self,rng):
        if rng.randrange(8)==0:
            return generation.active('SPLICE',self.words,rng)
        return self.sampler.baseline(self.role,self.shape,rng)

    def conditional_draw(self,known,rng,budget):
        if known:
            return self.words[generation.ticket(self.bounds,rng.random()*self.bounds[-1],self.audit)]
        for i in range(65536):
            if i%1024==1023:
                budget()
            word = self.draw(rng)
            if word not in self.stock.words:
                return word
        raise RuntimeError('NOVEL_DRAW_SAFETY_STOP')


def laws(q,known,q_known,gate,n,copies,branch_count):
    q_branch = q_known if known else 1-q_known
    m_branch = (page.PRIOR*q_branch+branch_count)/(page.PRIOR+n)
    m = float((page.PRIOR*q+copies)/(page.PRIOR+n))
    g = float(1-gate if known else gate)
    binary = [log2(p) for p in (q_branch,m_branch,g,g)]
    conditional = [log2(float(q)/q_branch),log2(m/m_branch)]*2
    scores = [a+b for a,b in zip(binary,conditional,strict=True)]
    assert abs(scores[0]-log2(float(q)))<1e-10 and abs(scores[1]-log2(m))<1e-10
    return scores,binary,conditional


def prepare_view(rows,queries,tables,stocks,audit,budget):
    fit = {}
    for fold in sorted(tables):
        subset = [r for r in rows if r['fold']!=fold]
        fit[fold] = count_fitting_folds(subset,audit),coverage.counts(subset,audit)
    samplers = {f:generation.Sampler(t,audit) for f,t in tables.items()}
    slots = {}
    for _,r,key in queries:
        role,fold,shape = r['role'],key[0],key[1:]
        slot = role,key
        if slot not in slots:
            fold_counts,group_counts = fit[fold]
            q = Spelling(role,key,stocks[key],tables[fold],samplers[fold],audit,budget)
            slots[slot] = q,fold_novel(fold_counts,role,shape),coverage.unseen(group_counts,role,shape)[1]
    return slots,[[f,[[list(k),v] for k,v in sorted(c.items())]] for f,(c,_) in sorted(fit.items())]


def score(queries,slots,audit,index,budget):
    history = defaultdict(Counter)
    branch_counts = Counter()
    group = defaultdict(list)
    scored = []
    for w,r,key in queries:
        budget()
        q,gate,group_gate = slots[r['role'],key]
        hkey = page.history_key(r,key)
        earlier = history[hkey]
        known = w in q.stock.words
        assert known!=r['novel']
        n = earlier.total()
        a = branch_counts[hkey,known]
        complete,binary,conditional = laws(q.probability(w),known,q.known,gate,n,earlier[w],a)
        fold_vs_group = binary[2]-log2(float(1-group_gate if known else group_gate))
        group[r['group']].append([*complete,fold_vs_group])
        scored.append([r['locus'],r['position'],r['group'],r['word_sha256'],known,n,earlier[w],a,complete,binary,conditional])
        earlier[w] += 1
        branch_counts[hkey,known] += 1
    contrasts = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for i,j in [*combinations(range(4),2),(4,None)]:
        label = LAWS[i]+'-'+LAWS[j] if j is not None else 'FOLD-GROUP_BINARY'
        details = []
        for g,items in sorted(group.items()):
            gain = fsum(row[i]-(row[j] if j is not None else 0) for row in items)
            details.append(dict(group=g,glyphs=len(items),gain_bits=gain))
        contrasts[label] = boot(details,1684000+index)
        contrasts[label]['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in details)
    return dict(scored=scored,contrasts=contrasts,
        fields=['locus','position','group','word_sha256','known','history_n','copy_hits','branch_n','log2','binary','conditional'],
        slot_forecasts=[[role,list(key),q.known,str(g),str(gg)] for (role,key),(q,g,gg) in sorted(slots.items())])


def generate(frame,slots,law,rng,budget):
    history = defaultdict(lambda:([],[],[]))
    words = []
    for i,(role,key,folio) in enumerate(frame):
        if i%1024==0:
            budget()
        q,gate,_ = slots[role,key]
        all_words,novel_words,known_words = history[folio,key[1:]]
        if law in ('GATE','GATECOPY'):
            known = rng.randrange(gate.denominator)>=gate.numerator
            eligible = known_words if known else novel_words
            branch = q.known if known else 1-q.known
            if law=='GATECOPY' and eligible and rng.random()*(page.PRIOR*branch+len(eligible))>=page.PRIOR*branch:
                w = rng.choice(eligible)
            else:
                w = q.conditional_draw(known,rng,budget)
        elif law=='COPY' and all_words and rng.randrange(page.PRIOR+len(all_words))>=page.PRIOR:
            w = rng.choice(all_words)
        else:
            w = q.draw(rng)
        if law in ('COPY','GATECOPY'):
            all_words.append(w)
            (known_words if w in q.stock.words else novel_words).append(w)
        words.append(w)
    return words


def panel(queries,slots,stocks,index,budget,checkpoint):
    layout,opportunities = generation.plan(queries)
    actual = [w for w,_,_ in queries]
    frame = [(r['role'],key,r['page']) for _,r,key in queries]
    shape_frame = [(role,key) for role,key,_ in frame]
    stock = {k:((),s.words) for k,s in stocks.items()}
    counts,observed = generation.panel(actual,layout,shape_frame,stock)
    models = {}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            seed = 1684100+10000*index+100*i+rep
            drawn = generate(frame,slots,law,Random(seed),budget)
            details,rates = generation.panel(drawn,layout,shape_frame,stock)
            rows.append(dict(seed=seed,hash=sha256(encode(drawn)).hexdigest(),details=details,rates=rates))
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
        rows,identities,observability = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        novel = sum(r['novel'] for _,r,_ in queries)
        assert owned or (len(queries),novel)==owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        support = page.sample_support(queries) | dict(offfold_novel=novel,known=len(queries)-novel,
            groups=len({r['group'] for _,r,_ in queries}))
        views[v] = dict(support=support,identities=identities,coverage=observability,rejected=rejected,stocks=roster)
        prepared[v] = rows,queries,tables,stocks
        checkpoint(dict(view=v,support=support))
    limits = {'words':1000,'offfold_novel':100,'known':100,'active':300,'groups':20}
    if any(any(v['support'][k]<n for k,n in limits.items()) for v in views.values()):
        return dict(outcome='UNASSESSABLE_COMMON_GATE_SUPPORT',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        rows,queries,tables,stocks = prepared[v]
        slots,fitting = prepare_view(rows,queries,tables,stocks,audit,budget)
        views[v].update(score(queries,slots,audit,i,budget),fitting=fitting)
        views[v]['panel'] = panel(queries,slots,stocks,i,budget,checkpoint)
    def win(k,sign):
        return all(sign*v['contrasts'][k]['summary']['mean']>.02 and
                   sign*v['contrasts'][k]['summary']['low' if sign==1 else 'high']>1e-10 for v in views.values())
    comparison = dict(page_after_gate=win('GATE-GATECOPY',-1),gate_alone=win('Q-GATE',-1),
                      gate_with_page=win('COPY-GATECOPY',-1),binary_fold_over_group=win('FOLD-GROUP_BINARY',1))
    joint = {law:all(v['panel']['models'][law]['passes'] for v in views.values()) for law in LAWS}
    return dict(outcome='PAGE_INFORMATION_BEYOND_COVERAGE' if comparison['page_after_gate'] else 'UNRESOLVED_COMMON_GATE',
                comparison=comparison,joint=joint,views=views,source_policy_counts=policy)


def qualify():
    page.qualify()
    rows = [dict(word=w,role='X',fold=f) for w,f in [('abad',0),('abad',1),('abod',0),('abod',0)]]
    for audit in (False,True):
        c = count_fitting_folds(rows,audit)
        assert c[()]==[4,2] and fold_novel(c,'X',(4,'a','d'))==Fraction(1,2)
        # Outer-fold words are absent before all counting and cannot alter the result.
        extended = rows+[dict(word='abod',role='X',fold=2)]
        assert count_fitting_folds([r for r in extended if r['fold']!=2],audit)==c
    for n in (0,3):
        values = [laws(p,i==0,.25,Fraction(3,5),n,n if i==2 else 0,n if i!=0 else 0)
                  for i,p in enumerate((Fraction(1,4),Fraction(1,4),Fraction(1,2)))]
        assert all(abs(fsum(2**value[0][i] for value in values)-1)<1e-12 for i in range(4))
        assert abs(2**values[0][0][2]-.4)<1e-12 and abs(2**values[0][0][3]-.4)<1e-12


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
        for row,split,folds in owned_source.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['fold incidence and isolation','known/novel complete law normalization','independent mass and sampler',
                'recursive generated histories','17,676 full-size rows and 392 draws','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==page.SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = base.load(owned_source.SPLIT),base.load(owned_source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(page.SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
