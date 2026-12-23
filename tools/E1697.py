"""Compare typed lexical affinities with aligned transcription differences."""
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
from tools import E1603 as align, E1690 as edit

page,base,edits,encode,prior = edit.page,edit.base,edit.edits,edit.encode,edit.prior
SOURCE = edit.SOURCE
OUT = 'results/E1697'
REG = 'data/metadata/E1697_registration.json'
PROTOCOL = 'experiments/E1697_ALIGNMENT_VS_TYPED_EDIT_PROTOCOL.md'
CODE = 'tools/E1697.py'
LAWS = ('FREQ','TYPED','ALIGN')
METRICS = ('MINIM_PATH','ALIGNED_PAIR_PATH')


def eligible(word):
    return 5<=len(word)<=12 and not (set(word)-set(edit.ALPHABET))


def pair(a,b):
    if len(a)!=len(b) or a[0]!=b[0] or a[-1]!=b[-1]:
        return ()
    changes = [(x,y) for x,y in zip(a,b,strict=True) if x!=y]
    return tuple(sorted(changes[0])) if len(changes)==1 else ()


def alignment(entries,audit,budget,owned):
    zl,it = [entries[v] for v in edits.VIEWS]
    common = sorted(zl.keys()&it.keys())
    assert owned or len(common)==679
    sizes = [(1+sum(map(len,zl[l]['tokens'][1:])))*(1+sum(map(len,it[l]['tokens'][1:]))) for l in common]
    if sum(sizes)>15_000_000 or max(sizes,default=0)>250_000:
        return [],dict(lines=len(common),cells=sum(sizes),maximum=max(sizes,default=0),passes=False)
    fit,receipts = [],[]
    totals = Counter()
    for locus in common:
        budget()
        a,b = zl[locus],it[locus]
        assert all(a[k]==b[k] for k in ('group','page','fold'))
        g,p,f = (a[k] for k in ('group','page','fold'))
        x,y = a['tokens'][1:],b['tokens'][1:]
        cost,count,_,matched = align.model.mapping(x,y,audit)
        rows = []
        for i,j in matched:
            w,u = x[i],y[j]
            typed = eligible(w) and eligible(u)
            change = pair(w,u) if typed else ()
            status = 'ALIGN_SUBSTITUTION' if change else 'MATCHED_ELIGIBLE' if typed else 'OUTSIDE_LENGTH_OR_ALPHABET'
            totals[status] += 1
            rows.append([i+1,j+1,edits.word_hash(w),edits.word_hash(u),status,list(change)])
            if typed:
                fit.append((g,f,w,u,change))
        receipts.append(dict(locus=locus,group=g,page=p,fold=f,cost=cost,optimal_paths=count,
            matched=rows,unmapped=[
                [[i+1,edits.word_hash(w)] for i,w in enumerate(seq) if i not in {ij[k] for ij in matched}]
                for k,seq in enumerate((x,y))]))
    assert owned or sum(totals.values())==4855
    return fit,dict(lines=len(common),cells=sum(sizes),maximum=max(sizes,default=0),passes=True,
                    counts=dict(totals),receipts=receipts)


def fit_edges(aligned,f,view,audit,budget):
    rows = [r for r in aligned if r[1]!=f]
    align_unique = {(g,w,u,c) for g,_,w,u,c in rows if c}
    cross = Counter(c for _,_,_,c in align_unique)
    words = {r[2+view] for r in rows}
    typed = edit.edge_counts(words,audit,budget)
    support = dict(aligned=cross.total(),aligned_groups=len({g for g,_,_,_ in align_unique}),typed=typed.total(),
                   matched_positions=len(rows))
    assert support['aligned']==len(align_unique)
    return typed,cross,support


def scaled_factor(counts,mass):
    if not counts or not mass:
        return {},{},Fraction()
    scale = Fraction(mass,counts.total())
    edges = {k:scale*c for k,c in counts.items()}
    degree = defaultdict(Fraction)
    for (a,b),w in edges.items():
        degree[a] += w
        degree[b] += w
    return edges,degree,sum(degree.values())


class Transitions:
    def __init__(self,rows,typed,cross,audit):
        self.audit = audit
        self.frequency = Counter()
        for r in rows:
            word = r['word']
            self.frequency.update((r['role'],len(word),i,word[i]) for i in range(1,len(word)-1))
        self.effective = min(typed.total(),cross.total())
        self.weights_by_pair = [scaled_factor(k,self.effective) for k in (typed,cross)]
        assert self.weights_by_pair[0][2]==self.weights_by_pair[1][2]==2*self.effective
        self.cross = set(cross)
        self.cache = {}

    def weights(self,law,role,length,i,source):
        key = law,role,length,i,source
        if key not in self.cache:
            chars = [c for c in edit.ALPHABET if c!=source]
            weights = []
            for c in chars:
                w = 1+self.frequency[role,length,i,c]
                if law>1 and self.effective:
                    edges,degree,total = self.weights_by_pair[law-2]
                    expected = degree.get(source,0)*degree.get(c,0)/(total-1)
                    w *= float((2+edges.get(tuple(sorted((source,c))),0))/(2+expected))
                weights.append(w)
            z = fsum(weights)
            self.cache[key] = chars,dict(zip(chars,(w/z for w in weights),strict=True)),page.generation.cumulative(weights)
        return self.cache[key]


def targets(queries,audit,budget):
    history = defaultdict(Counter)
    result = []
    strict = 0
    for w,r,key in queries:
        budget()
        earlier = history[page.history_key(r,key)]
        if r['novel'] and not earlier[w]:
            strict += 1
            if page.hits(w,earlier,audit):
                result.append((w,r,key,earlier.copy()))
        earlier[w] += 1
    return result,dict(strict=strict,targets=len(result),groups=len({r['group'] for _,r,_,_ in result}))


def flags(word,donors,model):
    changes = {pair(word,w) for w in donors}
    changes.discard(())
    assert changes
    return [any('i' in c or 'e' in c for c in changes),any(c in model.cross for c in changes)]


def score(frame,editors,audit,index):
    groups = defaultdict(list)
    rows,prepared = [],[]
    for w,r,key,history in frame:
        editor = editors[key]
        donors = [a for a,n in sorted(history.items()) if editor.possible(a) for _ in range(n)]
        total,paths,p = editor.forecast(w,r['role'],history)
        assert paths and total==len(donors) and all(x>0 for x in p)
        values = [log2(x) for x in p]
        groups[r['group']].append(values)
        outcomes = flags(w,donors,editor.transition)
        rows.append([r['locus'],r['position'],r['group'],r['word_sha256'],r['role'],list(key),total,paths,p,outcomes,
                     [[edits.word_hash(a),n] for a,n in sorted(history.items())]])
        prepared.append((w,r,editor,donors,outcomes))
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for i,j in combinations(range(3),2):
        detail = [dict(group=g,glyphs=len(r),gain_bits=fsum(x[i]-x[j] for x in r)) for g,r in sorted(groups.items())]
        b = boot(detail,1697000+index)
        b['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in detail)
        contrasts[LAWS[i]+'-'+LAWS[j]] = b
    return dict(ledger=rows,contrasts=contrasts),prepared


def rates(outcomes):
    by_group = defaultdict(list)
    for g,values in outcomes:
        by_group[g].append(values)
    details = {g:[len(rows),*[sum(r[j] for r in rows) for j in range(2)]] for g,rows in sorted(by_group.items())}
    return details,[1000*fsum(r[j+1]/r[0] for r in details.values())/len(details) for j in range(2)]


def panel(prepared,index,budget,checkpoint):
    observed_counts,observed = rates((r['group'],values) for _,r,_,_,values in prepared)
    models = {}
    for j,law in enumerate(LAWS):
        rows = []
        for i in range(page.REPLICATES):
            budget()
            seed = 1697100+10000*index+100*j+i
            rng = Random(seed)
            drawn,outcomes = [],[]
            for _,r,editor,donors,_ in prepared:
                word = editor.draw(rng.choice(donors),r['role'],j+1,rng,budget)
                drawn.append(word)
                outcomes.append((r['group'],flags(word,donors,editor.transition)))
            counts,values = rates(outcomes)
            rows.append(dict(seed=seed,hash=sha256(encode(drawn)).hexdigest(),counts=counts,rates=values))
        summary = {}
        for k,m in enumerate(METRICS):
            vals = [r['rates'][k] for r in rows]
            o,mean = observed[k],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=rows,summary=summary,passes=all(x['passes'] for x in summary.values()))
        checkpoint(dict(view=index,law=law,replicates=len(rows)))
    return dict(observed=observed,observed_counts=observed_counts,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    aligned,lineage = alignment(entries,audit,budget,owned)
    checkpoint(dict(stage='ALIGNMENT',counts=lineage.get('counts'),passes=lineage['passes']))
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT_COST',alignment=lineage,source_policy_counts=policy)
    views,prepared = {},{}
    for i,v in enumerate(edits.VIEWS):
        rows,identities,coverage = prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prepare(rows,audit,budget)
        assert owned or (len(queries),sum(r['novel'] for _,r,_ in queries))==edit.coverage.setup.owned_source.EXPECTED[v]
        queries = page.ordered(queries,identities)
        events,support = targets(queries,audit,budget)
        assert owned or support['targets']==[42,144][i]
        fits = {f:fit_edges(aligned,f,i,audit,budget) for f in sorted(tables)}
        receipts = {str(f):s | dict(typed_counts=[[list(k),n] for k,n in sorted(typed.items())],
            aligned_counts=[[list(k),n] for k,n in sorted(cross.items())],effective=min(typed.total(),cross.total()))
            for f,(typed,cross,s) in fits.items()}
        views[v] = dict(support=support,fits=receipts,identities=identities,coverage=coverage,rejected=rejected,stocks=roster)
        prepared[v] = rows,events,fits,stocks
        checkpoint(dict(view=v,support=support,fit_support={f:s for f,(_,_,s) in fits.items()}))
    output = dict(views=views,alignment=lineage,source_policy_counts=policy)
    if any(v['support']['targets']<30 or v['support']['groups']<10 or
           any(s['aligned']<20 or s['aligned_groups']<8 or s['typed']<20 for s in v['fits'].values()) for v in views.values()):
        return output | dict(outcome='UNASSESSABLE_ALIGNMENT_EDIT')
    for i,v in enumerate(edits.VIEWS):
        rows,events,fits,stocks = prepared[v]
        trans = {f:Transitions([r for r in rows if r['fold']!=f],a,b,audit) for f,(a,b,_) in fits.items()}
        keys = {k for _,_,k,_ in events}
        editors = {k:edit.Editor(stocks[k].words,trans[k[0]]) for k in keys}
        assessed,generated = score(events,editors,audit,i)
        views[v].update(assessed,panel=panel(generated,i,budget,checkpoint))
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        k,sign = (a+'-'+b,1) if forward else (b+'-'+a,-1)
        return all(sign*q['mean']>.05 and sign*q['low' if forward else 'high']>1e-10 for q in
                   (v['contrasts'][k]['summary'] for v in views.values()))
    winners = [a for a in LAWS if all(wins(a,b) for b in LAWS if a!=b)]
    assert len(winners)<=1
    joint = {m:all(v['panel']['models'][m]['passes'] for v in views.values()) for m in LAWS}
    return output | dict(outcome=winners[0]+'_WINS_ALIGNMENT_EDIT' if winners else 'UNRESOLVED_ALIGNMENT_EDIT',joint=joint)


def qualify():
    assert len(edit.coverage.setup.layout_metadata())==2
    align.qualify()
    assert pair('aaebd','aaobd')==('e','o') and not pair('aaebd','aaobe')
    words = ['aaabd','aaebd','aaobd']
    rows = [dict(role='BODY',word=w) for w in words]
    typed = Counter({('a','b'):8,('c','o'):2})
    cross = Counter({('a','e'):3,('b','o'):1})
    for audit in (False,True):
        model = Transitions(rows,typed,cross,audit)
        assert model.effective==4
        assert model.weights(3,'BODY',5,2,'a')[1]['e']>model.weights(2,'BODY',5,2,'a')[1]['e']
        donor = 'aaabd'
        stock = {'aaobd','aaabd'}
        editor = edit.Editor(stock,model)
        candidates = {donor[:i]+c+donor[i+1:] for i in range(1,len(donor)-1)
                      for c in edit.ALPHABET if c!=donor[i]}-stock
        probabilities = [editor.forecast(w,'BODY',Counter({donor:1}))[2] for w in sorted(candidates)]
        assert all(abs(fsum(r)-1)<1e-12 for r in zip(*probabilities,strict=True))


def fixture():
    zl = {}
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in edit.coverage.setup.owned_source.fixture():
        locus = row['locus_id']
        if row['source']=='ZL':
            zl[locus] = row['tokens']
        elif locus in zl:
            original = row['tokens']
            prefix = zl[locus]
            n = min(len(original),len(prefix))
            words = [*prefix[:n],*original[n:]]
            if row['source_line_start']%3:
                w = words[2]
                replacement = 'i' if w[1]!='i' else 'e'
                words[2] = w[:1]+replacement+w[2:]
            units = [['A'+codes[edit.ALPHABET.index(c)] for c in w] for w in words]
            spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
            row = row | dict(tokens=words,units=units,spans=spans)
        yield row,split,folds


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
    assert r['alignment']['lines']==682
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['all-optimal-path toy alignments','equal effective pair counts','full donor law normalization',
                'native metadata loader','682 invented common lines and 294 cohorts','full audit']))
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
    split,folds = edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
