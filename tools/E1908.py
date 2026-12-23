"""Measure recurrence and novelty under complete count-free editorial partition laws."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations
from math import exp2, fsum, log2
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1906 as sides

partition,markers = sides.partition,sides.markers
base,page,encode = sides.base,sides.page,sides.encode
SOURCE = sides.SOURCE
CODE = 'tools/E1908.py'
OUT = 'results/E1908'
REG = 'data/metadata/E1908_registration.json'
PROTOCOL = 'experiments/E1908_COUNT_FREE_RECURRENCE_PROTOCOL.md'
LAWS = ('WIDTH','BEFORE','SPELL')
MARGINS = dict(recurrence=.001,word_count=.25,novelty=.03)


class PosteriorLaw(partition.LineLaw):
    def __init__(self,entries,rows,audit):
        super().__init__(entries,rows,audit)
        counts = sides.known.joins.paired_counts(rows,self.model.convert)
        both = {k:z[1]/partition.LN2 for k,z in self.ratios.items()}
        self.before = sides.side_odds(counts,self.model.size,both,audit)[0]
        self.edge_opportunities = counts[0].total()

    def weight_graphs(self,raw,budget):
        text = self.model.convert(raw)
        n = len(text)
        nodes,topology,source,sink = partition.graph(n)
        graphs = [dict() for _ in LAWS]
        unigram = [0.]
        for c in text:
            unigram.append(unigram[-1]+self.log_symbol(self.maximum+1,0,(),1,c))
        cached = {}
        for node,targets in topology.items():
            budget()
            start = node[0]
            options = [[] for _ in LAWS]
            for dest,role in targets:
                end = dest[0]
                key = start,end,role
                if key not in cached:
                    width = end-start
                    prior = self.widths[role]
                    log_width = log2(prior[width]+exp2(-width)) if prior[width] else -width
                    log_width -= self.log_width_totals[role]
                    spelling = (unigram[end]-unigram[start] if width>self.maximum else
                        fsum(self.log_symbol(width,i,text[start+max(0,i-2):start+i],role,text[start+i]) for i in range(width)))
                    before = 0.
                    if end<n:
                        log_width += self.log_continue
                        before = self.before[text[end-1],text[end]]
                    cached[key] = log_width,log_width+before,log_width+spelling
                for z,weight in zip(options,cached[key],strict=True):
                    z.append((dest,weight))
            for graph,z in zip(graphs,options,strict=True):
                graph[node] = z
        return nodes,graphs,source,sink


def expected_words(raw,nodes,edges,source,sink,cuts,audit):
    backward = {sink:0.}
    for a in reversed(nodes[:-1]):
        backward[a] = partition.logsum([w+backward[b] for b,w in edges[a]])
    if audit:
        visit = defaultdict(float,{source:1.})
        def marginal(a,b,w):
            return visit[a]*exp2(w+backward[b]-backward[a])
    else:
        incoming = defaultdict(list)
        for a,options in edges.items():
            for b,w in options:
                incoming[b].append((a,w))
        forward = {source:0.}
        for b in nodes[1:]:
            forward[b] = partition.logsum([forward[a]+w for a,w in incoming[b]])
        assert abs(forward[sink]-backward[source])<1e-9
        def marginal(a,b,w):
            return exp2(forward[a]+w+backward[b]-forward[sink])
    words = defaultdict(float)
    for a in nodes[:-1]:
        for b,w in edges[a]:
            p = marginal(a,b,w)
            words[raw[a[0]:b[0]]] += p
            if audit:
                visit[b] += p
    assert not audit or abs(visit[sink]-1.)<1e-9
    assert abs(fsum(len(w)*p for w,p in words.items())-len(raw))<1e-8
    truth = [(i,1 if j==0 else 2) for j,i in enumerate(cuts)]+[sink]
    true_log_weight = fsum(next(w for d,w in edges[a] if d==b)
                           for a,b in zip([source,*truth[:-1]],truth,strict=True))
    return words,(true_log_weight-backward[source])/(len(cuts)+1)


class GroupMoments:
    def __init__(self):
        self.lines = 0
        self.words = Counter()
        self.expected_count = 0.
        self.novel = 0.
        self.collision = 0.
        self.opportunities = 0.
        self.log_scores = []

    def add(self,counts,stock,score=None):
        n = fsum(counts.values())
        self.collision += fsum(v*self.words[w] for w,v in counts.items())
        self.opportunities += n*self.expected_count
        self.novel += fsum(v for w,v in counts.items() if w not in stock)
        self.expected_count += n
        self.words.update(counts)
        self.lines += 1
        if score is not None:
            self.log_scores.append(score)

    def summary(self):
        line_pairs = self.lines*(self.lines-1)//2
        return dict(lines=self.lines,line_pairs=line_pairs,novel_words_per_line=self.novel/self.lines,
                    matches_per_line_pair=self.collision/line_pairs if line_pairs else None,
                    word_pairs_per_line_pair=self.opportunities/line_pairs if line_pairs else None,
                    recurrence=self.collision/self.opportunities if self.opportunities else None,
                    word_count=self.expected_count/self.lines,novelty=self.novel/self.expected_count,
                    log_score=fsum(self.log_scores)/self.lines if self.log_scores else None)


def score_group(rows,law,stock,audit,budget):
    moments = {name:GroupMoments() for name in ('OBSERVED',*LAWS)}
    for words in rows:
        budget()
        raw = ''.join(words)
        cuts = tuple(accumulate(map(len,words[:-1])))
        nodes,graphs,source,sink = law.weight_graphs(raw,budget)
        moments['OBSERVED'].add(Counter(words),stock)
        for name,graph in zip(LAWS,graphs,strict=True):
            expected,score = expected_words(raw,nodes,graph,source,sink,cuts,audit)
            moments[name].add(expected,stock,score)
    return {name:z.summary() for name,z in moments.items()}


def compare(ledger,seed,audit):
    result = {}
    for i,law in enumerate(LAWS):
        metrics = {}
        for j,(key,margin) in enumerate(MARGINS.items()):
            pairs = {g:(z[law][key],z['OBSERVED'][key]) for g,z in ledger.items() if z['OBSERVED'][key] is not None}
            if len(pairs)<2:
                continue
            d = {g:a-b for g,(a,b) in pairs.items()}
            summary = partition.effects.effect(d,seed+10*i+j,audit)[0]
            values = (summary['mean'],*summary['deletion'],*summary['range'])
            assessments = dict(
                within=max(map(abs,values))<margin,
                above=min(values)>margin,
                below=max(values)<-margin)
            metrics[key] = summary | assessments | dict(groups=len(pairs),margin=margin,
                expected=fsum(a for a,_ in pairs.values())/len(pairs),
                observed=fsum(b for _,b in pairs.values())/len(pairs))
        result[law] = metrics
    return result


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(view,src) in enumerate(entries.items()):
        rows = markers.spelling.project(src,audit,budget)
        ledger,fits = {},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fitting = [r for r in src.values() if r['fold']!=held]
            stock = {w for r in fitting for w in r['tokens']}
            query = defaultdict(list)
            for r in src.values():
                if r['fold']==held:
                    query[r['group']].append(r['tokens'])
            assert set(query).isdisjoint({r['group'] for r in fitting}) and set(query).isdisjoint(ledger)
            law = PosteriorLaw(fitting,[r for r in rows if r['fold']!=held],audit)
            for g in sorted(query):
                ledger[g] = score_group(query[g],law,stock,audit,budget)
            info = dict(fit_lines=len(fitting),query_lines=sum(map(len,query.values())),
                        groups=len(query),edge_opportunities=law.edge_opportunities)
            fits[str(held)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=view,fold=held,**info))
        lines = sum(z['OBSERVED']['lines'] for z in ledger.values())
        pair_groups = sum(z['OBSERVED']['line_pairs']>0 for z in ledger.values())
        support = lines>=200 and pair_groups>=25 and all(f['edge_opportunities']>=500 for f in fits.values())
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[view] = dict(support=support,lines=lines,groups=len(ledger),recurrence_groups=pair_groups,
            geometry=sha256(encode(geometry)).hexdigest(),ledger=ledger,fits=fits,
            comparison=compare(ledger,1908000+100*i,audit))
    eligible = all(z['support'] for z in views.values())
    qualified = [law for law in LAWS if eligible and all(
        all(z['comparison'][law][k]['within'] for k in MARGINS) for z in views.values())]
    outcome = 'UNASSESSABLE' if not eligible else 'JOINT_MATCH' if qualified else 'JOINT_MATCH_NOT_ESTABLISHED'
    return dict(outcome='COUNT_FREE_RECURRENCE_'+outcome,jointly_matching_models=qualified,views=views,
                source_policy_counts=policy)


def qualify():
    partition.qualify()
    raw = 'abcabc'
    nodes,topology,source,sink = partition.graph(len(raw))
    weighted = {a:[(b,-float((b[0]-a[0])**2)) for b,_ in rows] for a,rows in topology.items()}
    reference = Counter()
    mass = 0.
    for k in range(2,len(raw)):
        for cuts in combinations(range(1,len(raw)),k):
            prior = (0,*cuts)
            stops = (*cuts,len(raw))
            weight = exp2(-sum((b-a)**2 for a,b in zip(prior,stops,strict=True)))
            mass += weight
            reference.update({w:n*weight for w,n in Counter(raw[a:b] for a,b in zip(prior,stops,strict=True)).items()})
    for audit in (False,True):
        expected,score = expected_words(raw,nodes,weighted,source,sink,(2,4),audit)
        assert expected.keys()==reference.keys()
        assert max(abs(expected[w]-v/mass) for w,v in reference.items())<1e-12
        assert abs(score-(-12.-log2(mass))/3)<1e-12
    moment = GroupMoments()
    for z in ({'a':.5,'b':1.5},{'b':2.,'c':1.},{'a':2.,'b':1.}):
        moment.add(z,{'a','b'})
    r = moment.summary()
    assert r['matches_per_line_pair']==2.5 and r['word_pairs_per_line_pair']==7. and r['novelty']==.125


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert all(r['support'] and set(r['comparison'])==set(LAWS) for r in result['views'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exhaustive posterior expected word counts','independent path visits and word-length conservation',
                'cross-line pair arithmetic','both full-size invented phases']))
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
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
