"""Compare rate and likelihood calibration of the same conditional edit link."""
from collections import defaultdict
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
from tools import E1889 as endpoints, E1886 as labels_model, E1862 as coupling

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects,roles,mix = line.spelling,line.effects,line.roles,line.mix
SOURCE = line.SOURCE
OUT = 'results/E1891'
REG = 'data/metadata/E1891_registration.json'
PROTOCOL = 'experiments/E1891_FAMILIAR_EDIT_STRENGTH_PROTOCOL.md'
CODE = 'tools/E1891.py'


fixture = line.fixture
LAWS = ('IID','SCORE','RATE')
MAX_STRENGTH = .95


class ConditionalLink:
    def __init__(self,train,source,audit,budget):
        tuning = roles.tune(train,audit,budget)
        model = mix.MixtureLaw(train,audit)
        fit_folds = {r['fold'] for r in train}
        stock = {w for z in source.values() if z['fold'] in fit_folds for w in z['tokens']}
        self.state = labels_model.Conditioned(model,tuning[2]['weight'],stock)
        self.neighbors = coupling.neighbor_graph(self.state.stock,audit,budget)
        self.contexts = {}
        self.pairs = {}

    def distribution(self,width):
        if width not in self.contexts:
            values = {token:self.state.probabilities(w)[0] for w,token in self.state.by_width[width]}
            self.contexts[width] = coupling.distribution(values)[0]
        return self.contexts[width]

    def pair(self,a,b):
        key = len(a),len(b)
        if key not in self.pairs:
            p,q = map(self.distribution,key)
            pair = coupling.Pair(p,q,None,self.neighbors)
            if pair.scale:
                delta = fsum(p[x]*q[y]*pair.feature(x,y) for x in p for y in self.neighbors[x] if y in q)
            else:
                delta = 0.
            assert delta>=-1e-13
            common = p.keys()&q.keys()
            eq = fsum(p[w]*q[w] for w in sorted(common))
            eq_delta = fsum(p[w]*q[w]*pair.feature(w,w) for w in sorted(common))
            self.pairs[key] = pair,(pair.mean,max(0.,delta),eq,eq_delta)
        return self.pairs[key]


def project_fit(source, rows, fit_folds, query_fold, audit, budget):
    train = [r for r in rows if r['fold'] in fit_folds]
    query = [r for r in rows if r['fold']==query_fold]
    assert not ({r['group'] for r in train}&{r['group'] for r in query})
    link = ConditionalLink(train,source,audit,budget)
    groups,lines = {},defaultdict(list)
    for r in query:
        g = r['group']
        if g not in groups:
            groups[g] = dict(slots=0,edges=[],mismatch=0)
        groups[g]['slots'] += 1
        w = link.state.model.shared.convert(r['word'])
        familiar = w in link.state.stock
        groups[g]['mismatch'] += int(familiar==r['novel'])
        lines[r['locus']].append((r,w,familiar))
    for i,slots in enumerate(lines.values()):
        if i%100==0:
            budget()
        slots.sort(key=lambda z:z[0]['i'])
        for (r,a,known_a),(s,b,known_b) in zip(slots,slots[1:]):
            assert r['i']+1==s['i'] and r['group']==s['group']
            if known_a and known_b:
                if abs(len(a)-len(b))<=1:
                    pair,coefficients = link.pair(a,b)
                    feature = pair.feature(a,b)
                else:
                    feature,coefficients = 0.,(0.,0.,0.,0.)
                edit = spelling.one_edit(a,b,audit)
                groups[r['group']]['edges'].append((edit,a==b,feature,*coefficients))
    return groups,link.state.weight


def fit_score(groups):
    sufficient = [(z['slots'],[e[2] for e in z['edges']]) for z in groups.values()]
    def derivative(strength):
        return fsum(fsum(f/(1.+strength*f) for f in features)/n for n,features in sufficient)
    if derivative(0.)<=0.:
        return 0.
    if derivative(MAX_STRENGTH)>=0.:
        return MAX_STRENGTH
    low,high = 0.,MAX_STRENGTH
    for _ in range(45):
        mid = (low+high)/2
        if derivative(mid)>0.:
            low = mid
        else:
            high = mid
    return (low+high)/2


def fit_rate(groups):
    active = [z['edges'] for z in groups.values() if z['edges']]
    intercept = fsum(fsum(e[0]-e[3] for e in edges)/len(edges) for edges in active)
    slope = fsum(fsum(e[4] for e in edges)/len(edges) for edges in active)
    free = intercept/slope if slope>0. else None
    return max(0.,min(MAX_STRENGTH,free)) if free is not None else 0.,free


def summarize(groups, seed, audit):
    active = {g:z for g,z in groups.items() if z['edges']}
    results = {}
    for i,law in enumerate(LAWS):
        score = {}
        for g,z in groups.items():
            score[g] = fsum(log2(1.+z['strengths'][i]*e[2]) for e in z['edges'])/z['slots']
        stats = dict(score=score)
        for j,metric in enumerate(('one_edit','exact')):
            values = {}
            predictions = []
            for g,z in active.items():
                n = len(z['edges'])
                observed = sum(e[j] for e in z['edges'])/n
                predicted = fsum(e[3+2*j]+z['strengths'][i]*e[4+2*j] for e in z['edges'])/n
                values[g] = observed-predicted
                predictions.append(predicted)
            stats[metric] = dict(expected=fsum(predictions)/len(predictions),
                                 gap=effects.effect(values,seed+2*i+j,audit)[0])
        results[law] = stats
    comparisons = {}
    for i,(a,b) in enumerate((('SCORE','IID'),('RATE','IID'),('RATE','SCORE'))):
        v = {g:results[a]['score'][g]-results[b]['score'][g] for g in groups}
        comparisons[a+'_minus_'+b] = effects.effect(v,seed+6+i,audit)[0]
    return results,comparisons


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for vi,(view,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        ids = sorted({r['fold'] for r in rows})
        groups,training = {},{}
        calibrations_supported = True
        for i,held in enumerate(ids):
            budget()
            cal = ids[(i+1)%len(ids)]
            provisional,cal_weight = project_fit(source,rows,set(ids)-{held,cal},cal,audit,budget)
            cal_edges = sum(len(z['edges']) for z in provisional.values())
            cal_groups = sum(bool(z['edges']) for z in provisional.values())
            calibrations_supported &= cal_edges>=25 and cal_groups>=3
            score = fit_score(provisional)
            rate,uncapped = fit_rate(provisional)
            outer,weight = project_fit(source,rows,set(ids)-{held},held,audit,budget)
            assert not groups.keys()&outer.keys()
            for z in outer.values():
                z['strengths'] = (0.,score,rate)
            groups.update(outer)
            training[str(held)] = dict(calibration_fold=cal,training_mix_weight=weight,calibration_mix_weight=cal_weight,
                                       calibration_edges=cal_edges,calibration_groups=cal_groups,score_strength=score,
                                       rate_strength=rate,uncapped_rate_strength=uncapped,
                                       query=sum(z['slots'] for z in outer.values()))
            checkpoint(dict(view=view,fold=held,score_strength=score,rate_strength=rate))
        active = {g:z for g,z in groups.items() if z['edges']}
        edges = sum(len(z['edges']) for z in active.values())
        disagreement = sum(z['mismatch'] for z in groups.values())
        counts = {g:[sum(e[0] for e in z['edges']),len(z['edges'])] for g,z in active.items()}
        support = calibrations_supported and not disagreement and edges>=200 and len(active)>=20
        results,comparisons = summarize(groups,1891000+100*vi,audit) if support else ({},{})
        for v in results.values():
            del v['score']
        views[view] = dict(groups=len(active),edges=edges,support=support,label_disagreement=disagreement,
            geometry_sha=sha256(encode(geo)).hexdigest(),observed_counts=counts,training=training,
            models=results,comparisons=comparisons)
    supported = all(v['support'] for v in views.values())
    def rate_screen(v,law):
        g = v['models'][law]['one_edit']['gap']
        return (max(abs(g['mean']),*(abs(x) for x in g['deletion']))<=.005 and
                g['range'][0]<=0.<=g['range'][1])
    def score_screen(v,law):
        g = v['comparisons'][law+'_minus_IID']
        return min(g['mean'],*g['deletion'])>.015 and g['range'][0]>0.
    successful = [law for law in LAWS[1:] if supported and all(rate_screen(v,law) and
                  score_screen(v,law) for v in views.values())]
    traded = supported and all(rate_screen(v,'RATE') and not rate_screen(v,'SCORE') and
              v['comparisons']['RATE_minus_SCORE']['range'][1]<0 for v in views.values())
    status = ('UNASSESSABLE' if not supported else 'JOINT_PASS' if successful else
              'CALIBRATION_TRADEOFF' if traded else 'OPEN')
    return dict(outcome='FAMILIAR_EDIT_STRENGTH_'+status,
                decision=dict(status=status,joint_pass=successful,tradeoff=traded),
                views=views,source_policy_counts=policy)


def qualify():
    endpoints.qualify()
    # At these two opposing scores the weighted likelihood peaks at .5.
    a=dict(slots=10,edges=[(True,False,2.,.25,.5,0.,0.),
                           (False,True,-.4,.25,.5,0.,0.),
                           (False,True,-.4,.25,.5,0.,0.)])
    assert abs(fit_score({'a':a})-.5)<1e-12
    rate,free = fit_rate({'a':a})
    assert rate==free and abs(rate-1/6)<1e-12
    # The same data separates the calibration targets. Doubling observed
    # matches can drive the moment to a boundary without exceeding it.
    b=dict(slots=1,edges=[(True,False,.4,.25,.5,0.,0.)])
    assert fit_rate({'b':b})==(.95,1.5)
    assert fit_score({'b':b})==.95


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
            assert p['support'] and p['comparisons'] and p['edges']>=200
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['separate likelihood and moment optima','bounded strength','both full-size invented phases']))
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
