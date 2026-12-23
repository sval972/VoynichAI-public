"""Compare adjacent and line-wide recurrence at common conditional spelling marginals."""
from collections import defaultdict
from hashlib import sha256
from math import exp2, fsum, log2
from pathlib import Path
from random import Random
from statistics import median
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1892 as prior, E1889 as endpoints, E1862 as coupling

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1893'
REG = 'data/metadata/E1893_registration.json'
PROTOCOL = 'experiments/E1893_LINE_SHARED_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1893.py'




fixture = line.fixture
LAWS = ('IID','CHAIN','SHARED')
METRICS = ('adjacent_edit','adjacent_exact','distant_edit','distant_exact')
CAP = .90
GRID = [(i*.15,j*.15) for i in range(7) for j in range(7-i)]
REPLICATES = 19


def project_fit(source,rows,fit_folds,query_fold,audit,budget):
    train = [r for r in rows if r['fold'] in fit_folds]
    query = [r for r in rows if r['fold']==query_fold]
    assert not ({r['group'] for r in train}&{r['group'] for r in query})
    link = prior.JointLink(train,source,audit,budget)
    lines = defaultdict(list)
    mismatch = 0
    for r in query:
        w = link.state.model.shared.convert(r['word'])
        known = w in link.state.stock
        mismatch += int(known==r['novel'])
        lines[r['locus']].append((r['i'],r['group'],w if known else None))
    groups = defaultdict(list)
    for slots in lines.values():
        slots.sort()
        first,group,_ = slots[0]
        assert all(index==first+i and g==group for i,(index,g,_) in enumerate(slots))
        groups[group].append(tuple(w for _,_,w in slots))
    return link,dict(groups),mismatch


def geometry(words):
    indices = [i for i,w in enumerate(words) if w is not None]
    neighbors = [[] for _ in words]
    adjacent,distant = [],[]
    for k,i in enumerate(indices):
        for j in indices[k+1:]:
            target = adjacent if j==i+1 else distant
            target.append((i,j))
            if abs(len(words[i])-len(words[j]))<=1:
                neighbors[i].append(j)
                neighbors[j].append(i)
    return indices,neighbors,adjacent,distant


def features(words,link):
    indices,neighbors,_,_ = geometry(words)
    paths = {i:[] for i in indices}
    chain = []
    for i,targets in enumerate(neighbors):
        for j in targets:
            if j<i:
                continue
            row,_ = link.pair(words[i],words[j])
            paths[i].append(row)
            paths[j].append(row)
            if j==i+1:
                chain.append(row)
    return chain,tuple(paths.values())


def relative_scores(edge_features,strength):
    chain,paths = edge_features
    t,u = strength
    def path_score(path):
        return fsum(log2(1.+t*x+u*y) for x,y in path)
    local = path_score(chain)
    if not paths:
        return local,0.
    root_scores = [path_score(p) for p in paths]
    roof = max(root_scores)
    shared = roof+log2(fsum(exp2(v-roof) for v in root_scores)/len(paths))
    return local,shared


def fit(link,groups,budget):
    features_by_group = []
    for lines in groups.values():
        budget()
        features_by_group.append((sum(map(len,lines)),[features(w,link) for w in lines]))
    calibration = []
    for strength in GRID:
        budget()
        group_scores = [tuple(fsum(column)/n for column in zip(*(relative_scores(z,strength) for z in lines),strict=True))
                        for n,lines in features_by_group]
        totals = tuple(fsum(column)/len(group_scores) for column in zip(*group_scores,strict=True))
        calibration.append((strength,totals))
    def best(k):
        return max(calibration,key=lambda row:(round(row[1][k],12),-sum(row[0]),-row[0][0]))[0]
    return dict(IID=(0.,0.),CHAIN=best(0),SHARED=best(1))


def draw_familiar(link,width,rng):
    return link.state.sample(width,False,0,rng)


def draw_neighbor(link,parent,width,strength,rng):
    t,u = strength
    x = rng.random()*CAP
    if x>=t+u:
        return draw_familiar(link,width,rng)
    # Joint correction equals a mixture of the two capped component kernels
    # and an independent draw. Select the matching directional pair table.
    probe = next(iter(link.distribution(width)))
    link.pair(parent,probe)
    key = len(parent),width
    pair = link.pairs[key][0] if x<t else link.exact_pairs[key][0]
    pair.q_table = link.state.context(width,0)[1]
    return pair.right(parent,CAP,rng)


def sample(words,topology,link,law,strength,rng):
    indices,neighbors,_,_ = topology
    output = [None]*len(words)
    if not indices:
        return output
    if law=='SHARED':
        root = rng.choice(indices)
        output[root] = draw_familiar(link,len(words[root]),rng)
        linked = set(neighbors[root])
        for i in indices:
            if i!=root:
                width = len(words[i])
                output[i] = (draw_neighbor(link,output[root],width,strength,rng) if i in linked
                             else draw_familiar(link,width,rng))
    else:
        for i in indices:
            width = len(words[i])
            output[i] = (draw_neighbor(link,output[i-1],width,strength,rng)
                         if law=='CHAIN' and i-1 in neighbors[i] else draw_familiar(link,width,rng))
    assert all(w is None if a is None else w in link.state.stock and len(a)==len(w)
               for a,w in zip(words,output,strict=True))
    return output


def count_events(words, topology, audit):
    counts = []
    for panel in topology[2:]:
        counts.extend((sum(spelling.one_edit(words[i],words[j],audit) for i,j in panel),
                       sum(words[i]==words[j] for i,j in panel)))
    return counts


def generation(link,groups,strengths,seed,audit,budget):
    observed,denominators,results = {},{},{}
    for g,lines in groups.items():
        budget()
        observed[g] = [0]*4
        denominators[g] = [0]*4
        results[g] = {law:[] for law in LAWS}
        topologies = [geometry(w) for w in lines]
        for w,topology in zip(lines,topologies,strict=True):
            values = count_events(w,topology,audit)
            for i in range(4):
                observed[g][i] += values[i]
                denominators[g][i] += len(topology[2+i//2])
        for li,law in enumerate(LAWS):
            rng = Random(str(seed+li*100003)+':'+g)
            for j in range(REPLICATES):
                counts = [0]*4
                for w,topology in zip(lines,topologies,strict=True):
                    values = count_events(sample(w,topology,link,law,strengths[law],rng),topology,audit)
                    for i in range(4):
                        counts[i] += values[i]
                results[g][law].append(counts)
                budget()
    return observed,denominators,results


def summarize_rates(obs,den,reps,seed,audit):
    reports,support = {},{}
    for i,metric in enumerate(METRICS):
        active = [g for g in den if den[g][i]]
        count = sum(den[g][i] for g in active)
        support[metric] = dict(groups=len(active),pairs=count,passes=len(active)>=20 and count>=200)
        if not support[metric]['passes']:
            continue
        observed = fsum(obs[g][i]/den[g][i] for g in active)/len(active)
        reports[metric] = dict(observed=observed)
        for li,law in enumerate(LAWS):
            generated = {g:[row[i]/den[g][i] for row in reps[g][law]] for g in active}
            means = [fsum(generated[g][j] for g in active)/len(active) for j in range(REPLICATES)]
            differences = {g:obs[g][i]/den[g][i]-fsum(generated[g])/REPLICATES for g in active}
            effect = effects.effect(differences,seed+i*4+li,audit)[0]
            mid,lo,hi = median(means),min(means),max(means)
            passes = lo<=observed<=hi and abs(observed-mid)<=.005
            reports[metric][law] = dict(median=mid,min=lo,max=hi,gap=effect,passes=passes)
    return reports,support


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=edits.parse_records(raw,split,folds,audit,budget,owned)
    views={}
    for vi,(view,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        folds = sorted({r['fold'] for r in rows})
        obs,den,reps,gains,training = {},{},{},{},{}
        mismatch = 0
        supported = True
        seed = 1893000+100*vi
        for i,held in enumerate(folds):
            budget()
            cal = folds[(i+1)%len(folds)]
            provisional,calibration,_ = project_fit(source,rows,set(folds)-{held,cal},cal,audit,budget)
            active = [lines for lines in calibration.values() if any(sum(w is not None for w in z)>1 for z in lines)]
            edges = sum(len(geometry(w)[2])+len(geometry(w)[3]) for lines in active for w in lines)
            supported &= len(active)>=3 and edges>=25
            strengths = fit(provisional,calibration,budget)
            link,groups,difference = project_fit(source,rows,set(folds)-{held},held,audit,budget)
            mismatch += difference
            for g,lines in groups.items():
                n = sum(map(len,lines))
                saved = [features(w,link) for w in lines]
                a = fsum(relative_scores(z,strengths['CHAIN'])[0] for z in saved)/n
                b = fsum(relative_scores(z,strengths['SHARED'])[1] for z in saved)/n
                gains[g] = (a,b,b-a)
            observed,denominators,cohorts = generation(link,groups,strengths,seed+2100*i,audit,budget)
            assert not obs.keys()&observed.keys()
            obs.update(observed)
            den.update(denominators)
            reps.update(cohorts)
            training[str(held)] = dict(query=sum(len(w) for lines in groups.values() for w in lines),
                fit_mix_weight=link.state.weight,calibration_mix_weight=provisional.state.weight,
                calibration_fold=cal,calibration_groups=len(active),calibration_pairs=edges,strengths=strengths)
            checkpoint(dict(view=view,fold=held,strengths=strengths))
        rates,support = summarize_rates(obs,den,reps,seed,audit)
        supported &= mismatch==0 and all(q['passes'] for q in support.values())
        score = {key:effects.effect({g:v[j] for g,v in gains.items()},seed+30+j,audit)[0]
                 for j,key in enumerate(('CHAIN_minus_IID','SHARED_minus_IID','SHARED_minus_CHAIN'))}
        views[view] = dict(support=supported,rate_support=support,score=score,rates=rates,training=training,
            geometry_sha=sha256(encode(geo)).hexdigest(),label_disagreement=mismatch,
            adjacent_counts={g:[v[0],den[g][0],v[1]] for g,v in obs.items() if den[g][0]},
            observed_counts=obs,denominators=den,simulation_counts=reps)
    supported = all(p['support'] for p in views.values())
    def better(z,margin,sign=1):
        return min(sign*z['mean'],*(sign*x for x in z['deletion']))>margin and min(sign*x for x in z['range'])>0
    winners = []
    for law,direction in (('SHARED',1),('CHAIN',-1)):
        if supported and all(better(p['score'][law+'_minus_IID'],.015) and
                better(p['score']['SHARED_minus_CHAIN'],.005,direction) and
                all(p['rates'][m][law]['passes'] for m in METRICS) for p in views.values()):
            winners.append(law)
    status = 'UNASSESSABLE' if not supported else winners[0] if winners else 'OPEN'
    return dict(outcome='LINE_SHARED_RECURRENCE_'+status,decision=dict(status=status,winners=winners),
                views=views,source_policy_counts=policy)


def qualify():
    prior.qualify()
    # A two-word line gives the same star or adjacent law. A three-word
    # line can favor a distant pair only under one of the compared forms.
    z = (1.0,0.)
    assert relative_scores(([z],((z,),(z,))),(.45,0.))[0]==relative_scores(([z],((z,),(z,))),(.45,0.))[1]
    a,b = relative_scores(([],((z,),(),(z,))),(.45,0.))
    assert a==0. and b>0.
    words = [(0,),None,(1,), (3,3,3)]
    shape = geometry(words)
    assert shape==([0,2,3],[[2],[],[0],[]],[(2,3)],[(0,2),(0,3)])
    assert count_events(words,shape,False)==count_events(words,shape,True)==[0,0,1,0]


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
        assert len(r['views'])==2
        for name,p in r['views'].items():
            assert sum(x['query'] for x in p['training'].values())>=(5000 if name.startswith('ZL') else 12676)
            assert p['support'] and p['score'] and p['rate_support']['adjacent_edit']['pairs']>=200
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['two-word identity and three-word separation','actual gaps and both event classes','both full-size invented phases']))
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
