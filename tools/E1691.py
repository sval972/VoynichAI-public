"""Compare general interior length changes with literal i/e stretch edits."""
from collections import Counter, defaultdict
from functools import lru_cache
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
from tools import E1690 as edit

coverage,page,base,edits,encode,prior = edit.coverage,edit.page,edit.base,edit.edits,edit.encode,edit.prior
SOURCE = edit.SOURCE
OUT = 'results/E1691'
REG = 'data/metadata/E1691_registration.json'
PROTOCOL = 'experiments/E1691_INTERIOR_LENGTH_EDIT_PROTOCOL.md'
CODE = 'tools/E1691.py'
LAWS = ('NO_EDIT','GENERAL','STRETCH')
METRICS = (*page.METRICS,'ADJ_LENGTH','ADJ_STRETCH')
ALPHABET,R = edit.ALPHABET,edit.R
MINIMS = frozenset('ie')


def is_stretch(word,i):
    return word[i] in MINIMS and (word[i]==word[i-1] or word[i]==word[i+1])


def paths(a,b,audit):
    shorter,longer = sorted((a,b),key=len)
    assert len(longer)==len(shorter)+1 and (shorter[0],shorter[-1])==(longer[0],longer[-1])
    if not audit and not edits.model.adjacent(shorter,longer):
        return 0,0
    indices = [i for i in range(1,len(longer)-1) if longer[:i]+longer[i+1:]==shorter]
    return len(indices),sum(is_stretch(longer,i) for i in indices)


def duplicated(word):
    for i in range(1,len(word)):
        for c in sorted({word[i-1],word[i]}&MINIMS):
            yield word[:i]+c+word[i:]


class LengthEditor:
    def __init__(self,shape,stock):
        self.length = shape[0]
        self.stock = stock
        general,stretch = Counter(),Counter()
        for w in stock:
            for i in range(1,len(w)-1):
                short = w[:i]+w[i+1:]
                general[short] += 1
                stretch[short] += int(is_stretch(w,i))
        self.known_insertions = general,stretch
        self.verified = set()

    @lru_cache(maxsize=16384)
    def counts(self,donor):
        if len(donor)<self.length:
            all_known,stretch_known = self.known_insertions
            general = (len(donor)-1)*len(ALPHABET)-all_known[donor]
            stretch = sum(1 for _ in duplicated(donor))-stretch_known[donor]
        else:
            valid = [i for i in range(1,len(donor)-1) if donor[:i]+donor[i+1:] not in self.stock]
            general,stretch = len(valid),sum(is_stretch(donor,i) for i in valid)
        assert 0<=stretch<=general
        return general,stretch

    def checked_counts(self,donor,audit):
        expected = self.counts(donor)
        if audit and donor not in self.verified:
            if len(donor)<self.length:
                all_actions = [donor[:i]+c+donor[i:] for i in range(1,len(donor)) for c in ALPHABET]
                stretch_actions = list(duplicated(donor))
            else:
                all_actions = [donor[:i]+donor[i+1:] for i in range(1,len(donor)-1)]
                stretch_actions = [donor[:i]+donor[i+1:] for i in range(1,len(donor)-1) if is_stretch(donor,i)]
            assert expected==tuple(sum(x not in self.stock for x in seq) for seq in (all_actions,stretch_actions))
            self.verified.add(donor)
        return expected

    def forecast(self,word,donors,audit):
        terms = [[],[]]
        empty = [0,0]
        for donor,n in sorted(donors.items()):
            counts = self.checked_counts(donor,audit)
            raw = paths(donor,word,audit)
            for j in range(2):
                if counts[j]:
                    terms[j].append(n*raw[j]/counts[j])
                else:
                    assert raw[j]==0
                    empty[j] += n
        total = donors.total()
        return [fsum(a)/total if total else 0. for a in terms],empty

    def draw(self,donor,law,rng,budget):
        if law==2:
            actions = list(duplicated(donor)) if len(donor)<self.length else [
                donor[:i]+donor[i+1:] for i in range(1,len(donor)-1) if is_stretch(donor,i)]
            return rng.choice([w for w in actions if w not in self.stock])
        if len(donor)>self.length:
            actions = [donor[:i]+donor[i+1:] for i in range(1,len(donor)-1)]
            return rng.choice([w for w in actions if w not in self.stock])
        for j in range(65536):
            if j%1024==1023:
                budget()
            i = 1+rng.randrange(len(donor)-1)
            word = donor[:i]+rng.choice(ALPHABET)+donor[i:]
            if word not in self.stock:
                return word
        raise RuntimeError('LENGTH_DRAW_SAFETY_STOP')


def cross(history,folio,shape):
    length,first,last = shape
    return history[folio,(length-1,first,last)],history[folio,(length+1,first,last)]


def support_of(queries,audit,budget):
    history = defaultdict(Counter)
    counts = [0,0,0]
    groups = [set(),set(),set()]
    for w,r,key in queries:
        budget()
        shape,folio = key[1:],r['page']
        own = history[folio,shape]
        if r['novel'] and not own[w]:
            smaller,larger = cross(history,folio,shape)
            hits = [paths(d,w,audit) for d in sorted(smaller.keys()|larger.keys())]
            for j,yes in enumerate((True,any(h[0] for h in hits),any(h[1] for h in hits))):
                if yes:
                    counts[j] += 1
                    groups[j].add(r['group'])
        own[w] += 1
    return dict(words=counts,groups=list(map(len,groups)))


def fit_view(rows,identities,tables,stocks,queries,audit,budget):
    fits,receipts = {},{}
    for f in sorted(tables):
        events,receipt = coverage.inner_events(rows,identities,f,audit,budget)
        fits[f] = coverage.fitted(events,audit)
        receipts[str(f)] = receipt
    samplers = {f:page.generation.Sampler(t,audit) for f,t in tables.items()}
    editors,slots = {},{}
    for _,r,key in queries:
        f,shape,role = key[0],key[1:],r['role']
        slot = role,key
        if key not in editors:
            editors[key] = LengthEditor(shape,stocks[key].words)
        if slot not in slots:
            q = coverage.spelling.Spelling(role,key,stocks[key],tables[f],samplers[f],audit,budget)
            theta,_ = coverage.lookups(fits[f],role,shape,0)
            slots[slot] = q,theta
    return slots,editors,receipts


def score(queries,slots,editors,audit,index,budget):
    history = defaultdict(Counter)
    novel_counts = Counter()
    groups = defaultdict(list)
    rows = []
    for word,r,key in queries:
        budget()
        folio,shape,role,y = r['page'],key[1:],r['role'],r['novel']
        q,theta = slots[role,key]
        hkey = folio,shape
        earlier = history[hkey]
        n,repeat,h = earlier.total(),earlier[word],novel_counts[hkey]
        p = coverage.mixed(float(q.probability(word)),1-q.known,theta,y,n,repeat)
        membership = (R*theta+h)/(R+n)
        smaller,larger = cross(history,folio,shape)
        if y and (smaller or larger):
            donors = smaller+larger
            total = donors.total()
            proposal,empty = editors[key].forecast(word,donors,audit)
            scores = [log2(p),*[log2(((R+dead)*p+total*membership*d)/(R+total))
                                for dead,d in zip(empty,proposal,strict=True)]]
        else:
            total,proposal,empty = 0,[0.,0.],[0,0]
            scores = [log2(p)]*3
        strict = y and not repeat
        groups[r['group']].append((strict,scores))
        rows.append([r['locus'],r['position'],r['group'],r['word_sha256'],strict,y,n,h,total,empty,proposal,scores])
        earlier[word] += 1
        novel_counts[hkey] += int(y)
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for j,c in enumerate(('ALL','STRICT')):
        result = {}
        for a,b in combinations(range(3),2):
            detail = []
            for g,data in sorted(groups.items()):
                gains = [s[a]-s[b] for strict,s in data if c=='ALL' or strict]
                if gains:
                    detail.append(dict(group=g,glyphs=len(gains),gain_bits=fsum(gains)))
            summary = boot(detail,1691000+2*index+j)
            summary['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in detail)
            result[LAWS[a]+'-'+LAWS[b]] = summary
        comparisons[c] = result
    return dict(scored=rows,contrasts=comparisons,
        slots=[[role,list(k),theta,1-q.known] for (role,k),(q,theta) in sorted(slots.items())])


def generate(frame,slots,editors,law,membership_rng,spelling_rng,budget):
    history = defaultdict(list)
    memberships = defaultdict(lambda:([],[]))
    output,flags = [],bytearray()
    for i,(role,key,folio) in enumerate(frame):
        if i%1024==0:
            budget()
        q,theta = slots[role,key]
        shape = key[1:]
        familiar,novel = memberships[folio,shape]
        n = len(familiar)+len(novel)
        y = membership_rng.random()<(R*theta+len(novel))/(R+n)
        branch = novel if y else familiar
        word = None
        if y and law:
            a,b = cross(history,folio,shape)
            total = len(a)+len(b)
            if total and spelling_rng.randrange(R+total)>=R:
                rank = spelling_rng.randrange(total)
                donor = a[rank] if rank<len(a) else b[rank-len(a)]
                if editors[key].counts(donor)[law-1]:
                    word = editors[key].draw(donor,law,spelling_rng,budget)
        if word is None:
            fresh = R*(theta if y else 1-theta)
            if branch and spelling_rng.random()*(fresh+len(branch))>=fresh:
                word = spelling_rng.choice(branch)
            else:
                word = q.conditional_draw(not y,spelling_rng,budget)
        assert y==(word not in q.stock.words)
        history[folio,shape].append(word)
        branch.append(word)
        output.append(word)
        flags.append(int(y))
    return output,sha256(flags).hexdigest()


def adjacency(shape_frame,layout):
    edges = {}
    for g,(_,pairs,_) in layout.items():
        qualified = []
        for i,j in pairs:
            a,b = shape_frame[i][1][1:],shape_frame[j][1][1:]
            if abs(a[0]-b[0])==1 and a[1:]==b[1:]:
                qualified.append((i,j))
        if qualified:
            edges[g] = qualified
    return edges


def rates(words,layout,shape_frame,stock,edges,audit):
    detail,values = page.generation.panel(words,layout,shape_frame,stock)
    by_metric = [[],[]]
    for g,pairs in edges.items():
        p = [paths(words[i],words[j],audit) for i,j in pairs]
        counts = [sum(v[k]>0 for v in p) for k in range(2)]
        detail[g].extend([len(p),*counts])
        for k,n in enumerate(counts):
            by_metric[k].append(n/len(p))
    extra = [1000*fsum(p)/len(p) for p in by_metric] if edges else []
    return detail,values+extra


def panel(queries,slots,editors,stocks,audit,index,budget,checkpoint):
    layout,opportunities = page.generation.plan(queries)
    actual = [w for w,_,_ in queries]
    frame = [(r['role'],key,r['page']) for _,r,key in queries]
    shape_frame = [(role,key) for role,key,_ in frame]
    stock = {k:((),s.words) for k,s in stocks.items()}
    edges = adjacency(shape_frame,layout)
    enough = len(edges)>=12 and sum(map(len,edges.values()))>=100
    counts,observed = rates(actual,layout,shape_frame,stock,edges,audit)
    models,membership_hashes = {},{}
    for i,law in enumerate(LAWS):
        rows = []
        for rep in range(page.REPLICATES):
            budget()
            m_seed = 1691100+10000*index+rep
            seed = 1691200+10000*index+100*i+rep
            drawn,m_hash = generate(frame,slots,editors,i,Random(m_seed),Random(seed),budget)
            assert membership_hashes.setdefault(rep,m_hash)==m_hash
            details,values = rates(drawn,layout,shape_frame,stock,edges,audit)
            rows.append(dict(seed=seed,membership_seed=m_seed,membership_hash=m_hash,
                             hash=sha256(encode(drawn)).hexdigest(),details=details,rates=values))
            if rep%10==9 or rep==page.REPLICATES-1:
                checkpoint(dict(view=index,law=law,replicates=rep+1,last_hash=rows[-1]['hash']))
        summary = {}
        for j,(m,o) in enumerate(zip(METRICS,observed)):
            vals = [r['rates'][j] for r in rows]
            mean,low,high = fsum(vals)/len(vals),min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=enough and all(x['passes'] for x in summary.values()))
    opportunities.update(length_pairs=sum(map(len,edges.values())),length_groups=len(edges),length_panel_passes_support=enough)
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
    if any(any(n<min_n or g<min_g for n,g,min_n,min_g in
               zip(v['support']['words'],v['support']['groups'],(50,30,15),(12,10,8),strict=True))
           for v in views.values()):
        return dict(outcome='UNASSESSABLE_LENGTH_EDIT',views=views,source_policy_counts=policy)
    for i,v in enumerate(edits.VIEWS):
        LengthEditor.counts.cache_clear()
        rows,identities,queries,tables,stocks = prepared[v]
        slots,editors,fits = fit_view(rows,identities,tables,stocks,queries,audit,budget)
        views[v].update(score(queries,slots,editors,audit,i,budget),fits=fits)
        views[v]['panel'] = panel(queries,slots,editors,stocks,audit,i,budget,checkpoint)
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        key,sign = (a+'-'+b,1) if forward else (b+'-'+a,-1)
        return all(sign*q['mean']>.02 and sign*q['low' if forward else 'high']>1e-10 for q in
                   (v['contrasts']['STRICT'][key]['summary'] for v in views.values()))
    winners = [a for a in LAWS[1:] if all(wins(a,b) for b in LAWS if a!=b)]
    assert len(winners)<=1
    joint = {k:all(v['panel']['models'][k]['passes'] for v in views.values()) for k in LAWS}
    return dict(outcome=winners[0]+'_WINS_LENGTH_EDIT' if winners else 'UNRESOLVED_LENGTH_EDIT',
                joint=joint,views=views,source_policy_counts=policy)


def qualify():
    assert len(coverage.setup.layout_metadata())==2
    a,b,c = 'aeod','aeeod','aeood'
    for audit in (False,True):
        assert paths(a,b,audit)==paths(b,a,audit)==(2,2)
        assert paths(a,c,audit)==(2,0)
        lengthening = LengthEditor((5,'a','d'),frozenset({b,c}))
        assert lengthening.checked_counts(a,audit)==(3*len(ALPHABET)-4,0)
        shortening = LengthEditor((4,'a','d'),frozenset({'aeed'}))
        assert shortening.checked_counts(b,audit)==(2,2)
        for donor,stock in ((a,lengthening),(b,shortening)):
            length = stock.length
            if len(donor)<length:
                actions = {donor[:i]+x+donor[i:] for i in range(1,len(donor)) for x in ALPHABET}
            else:
                actions = {donor[:i]+donor[i+1:] for i in range(1,len(donor)-1)}
            probabilities = [stock.forecast(w,Counter({donor:1}),audit)[0] for w in sorted(actions-stock.stock)]
            expected = [int(x>0) for x in stock.counts(donor)]
            assert all(abs(fsum(p)-q)<1e-12 for p,q in zip(zip(*probabilities,strict=True),expected,strict=True))


def fixture():
    codes = '123456789abcdefghijklmnopq'
    abc = 'abcdy'
    for row,split,folds in coverage.setup.owned_source.fixture():
        batch = (row['source_line_start']-1)//45
        words = []
        for i in range(len(row['tokens'])):
            base_index = (batch//2)*16+i
            stem = ''.join(abc[(base_index//5**j)%5] for j in range(4))
            repeat = 1+(batch+i)%2
            w = 'a'+stem+'e'*repeat+abc[row['fold']]+'d'
            if i>=len(row['tokens'])-2:
                w = 'a'+('o' if i%2 else 'a')*(len(w)-2)+'d'
            words.append(w)
        units = [['A'+codes[ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['scored']) for v in r['views'].values())==17676
    assert all(v['panel']['opportunities']['length_panel_passes_support'] for v in r['views'].values())
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['repeated-site multiplicity','known stock subtraction both directions','proper fallback',
                'matched novelty streams','native metadata loader','17,676 full-size rows and 294 assignments','complete audit']))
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
