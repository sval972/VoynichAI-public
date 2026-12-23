"""Compare exact, edit, and joint links at common conditional spelling marginals."""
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
from tools import E1891 as prior, E1889 as endpoints, E1862 as coupling

line = endpoints.line

base,page,edits,aligned,encode = line.base,line.page,line.edits,line.aligned,line.encode
spelling,effects = line.spelling,line.effects
SOURCE = line.SOURCE
OUT = 'results/E1892'
REG = 'data/metadata/E1892_registration.json'
PROTOCOL = 'experiments/E1892_JOINT_LOCAL_RECURRENCE_PROTOCOL.md'
CODE = 'tools/E1892.py'



fixture = line.fixture
LAWS = ('IID','EDIT','EXACT','JOINT')
EVENTS = ('one_edit','exact')
MAX_TICKS = 19
STEP = .05


class JointLink(prior.ConditionalLink):
    def __init__(self,train,source,audit,budget):
        super().__init__(train,source,audit,budget)
        self.identity = {w:(w,) for w in self.state.stock}
        self.exact_pairs = {}

    def pair(self,a,b):
        edit, (edit_rate, edit_slope, exact_rate, exact_edit_slope) = super().pair(a,b)
        key = len(a),len(b)
        if key not in self.exact_pairs:
            exact = coupling.Pair(edit.p,edit.q,None,self.identity)
            edit_exact_slope = fsum(edit.p[x]*edit.q[y]*exact.feature(x,y)
                                    for x in edit.p for y in self.neighbors[x] if y in edit.q)
            exact_slope = fsum(edit.p[x]*edit.q[x]*exact.feature(x,x)
                               for x in sorted(edit.p.keys()&edit.q.keys()))
            assert abs(exact.mean-exact_rate)<1e-12 and exact_slope>=-1e-13
            self.exact_pairs[key] = exact,((edit_rate,edit_slope,edit_exact_slope),
                                          (exact_rate,exact_edit_slope,max(0.,exact_slope)))
        exact,coefficients = self.exact_pairs[key]
        return (edit.feature(a,b),exact.feature(a,b)),coefficients


def project_fit(source, rows, fit_folds, query_fold, audit, budget):
    train = [r for r in rows if r['fold'] in fit_folds]
    query = [r for r in rows if r['fold']==query_fold]
    assert not ({r['group'] for r in train}&{r['group'] for r in query})
    link = JointLink(train,source,audit,budget)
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
                    features,coefficients = link.pair(a,b)
                else:
                    features,coefficients = (0.,0.),((0.,0.,0.),(0.,0.,0.))
                observed = spelling.one_edit(a,b,audit),a==b
                groups[r['group']]['edges'].append((observed,features,coefficients))
    return groups,link.state.weight



def fit_strengths(groups):
    weighted = [(1./z['slots'],[e[1] for e in z['edges']]) for z in groups.values()]
    scores = {}
    for edit_tick in range(MAX_TICKS+1):
        for exact_tick in range(MAX_TICKS-edit_tick+1):
            t,u = edit_tick*STEP,exact_tick*STEP
            scores[edit_tick,exact_tick] = fsum(weight*fsum(log2(1.+t*x+u*y) for x,y in edges)
                                                 for weight,edges in weighted)
    # Prefer smaller total strength, then smaller edit strength for ties.
    def best(pairs):
        t,u = max(pairs,key=lambda k:(round(scores[k],12),-sum(k),-k[0]))
        return t*STEP,u*STEP
    return dict(IID=(0.,0.),
                EDIT=best((i,0) for i in range(MAX_TICKS+1)),
                EXACT=best((0,i) for i in range(MAX_TICKS+1)),
                JOINT=best(scores))


def prediction(coefficients,strength):
    base_rate,edit_slope,exact_slope = coefficients
    return fsum((base_rate,strength[0]*edit_slope,strength[1]*exact_slope))


def common_capacity(active):
    coefficients = []
    for i in range(2):
        n = len(active)
        observed = fsum(sum(e[0][i] for e in z['edges'])/len(z['edges']) for z in active.values())/n
        averages = [fsum(fsum(e[2][i][j] for e in z['edges'])/len(z['edges'])
                         for z in active.values())/n for j in range(3)]
        coefficients.append((observed,*averages))
    target,base_rate,a,b = coefficients[0]
    target2,base_rate2,c,d = coefficients[1]
    determinant = a*d-b*c
    common = None
    if abs(determinant)>1e-12:
        edit_gap,exact_gap = target-base_rate,target2-base_rate2
        common = ((d*edit_gap-b*exact_gap)/determinant,(a*exact_gap-c*edit_gap)/determinant)
    feasible = bool(common and min(common)>=-1e-12 and sum(common)<=MAX_TICKS*STEP+1e-12)
    return dict(rows=coefficients,required_common_weights=common,common_point_feasible=feasible)


def summarize(groups, seed, audit):
    active = {g:z for g,z in groups.items() if z['edges']}
    results,scores = {},{}
    for i,law in enumerate(LAWS):
        scores[law] = {}
        moments = {}
        for g,z in groups.items():
            t,u = z['strengths'][law]
            scores[law][g] = fsum(log2(1.+t*features[0]+u*features[1])
                                  for _,features,_ in z['edges'])/z['slots']
        for j,metric in enumerate(EVENTS):
            values,predictions = {},[]
            for g,z in active.items():
                n = len(z['edges'])
                observed = sum(e[0][j] for e in z['edges'])/n
                predicted = fsum(prediction(e[2][j],z['strengths'][law]) for e in z['edges'])/n
                values[g] = observed-predicted
                predictions.append(predicted)
            moments[metric] = dict(expected=fsum(predictions)/len(predictions),
                                   gap=effects.effect(values,seed+2*i+j,audit)[0])
        results[law] = moments
    comparisons = {}
    contrasts = (('EDIT','IID'),('EXACT','IID'),('JOINT','IID'),('JOINT','EDIT'),('JOINT','EXACT'))
    for i,(a,b) in enumerate(contrasts):
        gains = {g:scores[a][g]-scores[b][g] for g in groups}
        comparisons[a+'_minus_'+b] = effects.effect(gains,seed+12+i,audit)[0]
    return results,comparisons,common_capacity(active)


def rate_screen(gap):
    return (max(abs(gap['mean']),*(abs(x) for x in gap['deletion']))<=.005
            and gap['range'][0]<=0.<=gap['range'][1])


def score_screen(gap,margin):
    return min(gap['mean'],*gap['deletion'])>margin and gap['range'][0]>0.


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
            strengths = fit_strengths(provisional)
            outer,weight = project_fit(source,rows,set(ids)-{held},held,audit,budget)
            assert not groups.keys()&outer.keys()
            for z in outer.values():
                z['strengths'] = strengths
            groups.update(outer)
            training[str(held)] = dict(calibration_fold=cal,training_mix_weight=weight,calibration_mix_weight=cal_weight,
                                       calibration_edges=cal_edges,calibration_groups=cal_groups,
                                       strengths=strengths,query=sum(z['slots'] for z in outer.values()))
            checkpoint(dict(view=view,fold=held,strengths=strengths))
        active = {g:z for g,z in groups.items() if z['edges']}
        edges = sum(len(z['edges']) for z in active.values())
        disagreement = sum(z['mismatch'] for z in groups.values())
        counts = {g:[sum(e[0][0] for e in z['edges']),len(z['edges'])] for g,z in active.items()}
        exact_counts = {g:sum(e[0][1] for e in z['edges']) for g,z in active.items()}
        support = calibrations_supported and not disagreement and edges>=200 and len(active)>=20
        results,comparisons,capacity = summarize(groups,1892000+100*vi,audit) if support else ({},{},None)
        views[view] = dict(groups=len(active),edges=edges,support=support,label_disagreement=disagreement,
            geometry_sha=sha256(encode(geo)).hexdigest(),observed_counts=counts,exact_counts=exact_counts,
            training=training,models=results,comparisons=comparisons,capacity=capacity)
    supported = all(v['support'] for v in views.values())
    screens = {name:dict(rates={m:rate_screen(v['models']['JOINT'][m]['gap']) for m in EVENTS},
                 scores={rival:score_screen(v['comparisons']['JOINT_minus_'+rival],margin)
                         for rival,margin in (('IID',.015),('EDIT',.005),('EXACT',.005))})
               for name,v in views.items() if v['support']}
    rates_pass = supported and all(all(z['rates'].values()) for z in screens.values())
    scores_pass = supported and all(all(z['scores'].values()) for z in screens.values())
    status = ('UNASSESSABLE' if not supported else 'JOINT_PASS' if rates_pass and scores_pass else
              'RATES_ONLY' if rates_pass else 'SCORES_ONLY' if scores_pass else 'OPEN')
    return dict(outcome='JOINT_LOCAL_RECURRENCE_'+status,
                decision=dict(status=status,rates_pass=rates_pass,scores_pass=scores_pass,screens=screens),
                views=views,source_policy_counts=policy)



def qualify():
    prior.qualify()
    p = {(0,):.35,(1,):.4,(2,):.25}
    graph = {(0,):((1,),),(1,):((0,),(2,)),(2,):((1,),)}
    edit = coupling.Pair(p,p,None,graph)
    exact = coupling.Pair(p,p,None,{w:(w,) for w in p})
    for t,u in ((0.,0.),(.2,.5),(.45,.5)):
        joint = {(x,y):p[x]*p[y]*(1.+t*edit.feature(x,y)+u*exact.feature(x,y))
                 for x in p for y in p}
        assert all(q>0 for q in joint.values())
        for w,q in p.items():
            assert abs(fsum(joint[w,z] for z in p)-q)<1e-12
            assert abs(fsum(joint[z,w] for z in p)-q)<1e-12
        for event,criterion in ((edit,lambda x,y:y in graph[x]),(exact,lambda x,y:x==y)):
            pairs = [(x,y) for x in p for y in p if criterion(x,y)]
            a = fsum(p[x]*p[y]*edit.feature(x,y) for x,y in pairs)
            b = fsum(p[x]*p[y]*exact.feature(x,y) for x,y in pairs)
            assert abs(prediction((event.mean,a,b),(t,u))-fsum(joint[e] for e in pairs))<1e-12
    features = [(2.,0.),(0.,2.),(-.4,0.),(-.4,0.),(0.,-.4),(0.,-.4)]
    w = fit_strengths({'group':dict(slots=7,edges=[(None,f,None) for f in features])})
    assert w['EDIT']==(.5,0.) and w['EXACT']==(0.,.5)
    assert abs(sum(w['JOINT'])-.95)<1e-12 and min(w['JOINT'])>=.45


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
        checks=['enumerated joint marginals and event probabilities','fair strength search','both full-size invented phases']))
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
