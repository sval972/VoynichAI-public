"""Evaluate the maximum familiar-pair edit rate under fixed slot probabilities."""
from collections import Counter
from hashlib import sha256
from math import fsum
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
OUT = 'results/E1890'
REG = 'data/metadata/E1890_registration.json'
PROTOCOL = 'experiments/E1890_FAMILIAR_EDIT_CAPACITY_PROTOCOL.md'
CODE = 'tools/E1890.py'

LAWS = endpoints.LAWS
fixture = line.fixture
METRICS = ('iid', 'registered_upper', 'centered_upper', 'all_couplings_lower', 'all_couplings_upper')
MARGIN = .005


def greedy_mass(left, right, neighbors):
    remaining = right.copy()
    moved = []
    for word, mass in sorted(left.items(), key=lambda item: (-item[1], item[0])):
        for other in neighbors[word]:
            if other in remaining:
                send = min(mass, remaining[other])
                moved.append(send)
                remaining[other] -= send
                mass -= send
                if mass == 0.:
                    break
    return fsum(moved)


def capacities(left, right, neighbors, audit):
    law = coupling.Pair(left, right, None, neighbors)
    # The centered edit indicator has mean zero against every row and column.
    # Its squared norm is also the slope of expected edit mass in the link.
    if audit:
        slope = fsum(left[x]*right[y]*(1-law.row[x]-law.col[y]+law.mean)
                     for x in left for y in neighbors[x] if y in right)
    else:
        slope = fsum((law.mean, law.mean**2, -fsum(left[x]*r*r for x,r in law.row.items()),
                      -fsum(right[y]*c*c for y,c in law.col.items())))
    assert slope >= -1e-13
    slope = max(0., slope)
    # For an edit edge, row+column-mean <= 1 by an independent union bound.
    # A negative centered feature can therefore only occur off an edit edge.
    columns = sorted(law.col, key=lambda y: (-law.col[y], y))
    penalty = 0.
    for x,r in law.row.items():
        best_nonedge = next((law.col[y] for y in columns if y not in neighbors[x]), -1.)
        penalty = max(penalty, r+best_nonedge-law.mean)
    assert penalty<=law.scale+1e-12
    legal = law.mean+slope/penalty if penalty>1e-13 else law.mean
    if penalty<=1e-13:
        assert slope<1e-13
        # A small positive denominator can hide a finite ratio. Keep an upper
        # bound if the residual is numerically too small to certify as zero.
        if penalty>0 or slope>0:
            legal = 1.
    registered = law.mean+.95*slope/law.scale if law.scale>0 else law.mean
    # Arbitrary pair laws cannot send more edit mass through a row or column
    # than either that word's mass or all its compatible partners combined.
    upper = min(fsum(min(p,law.row[x]) for x,p in left.items()),
                fsum(min(q,law.col[y]) for y,q in right.items()))
    # Greedy edge allocations are feasible. Couple the leftover marginals by
    # their independent product and omit that additional nonnegative edit mass.
    lower = max(law.mean,greedy_mass(left,right,neighbors),greedy_mass(right,left,neighbors))
    assert legal+1e-12>=registered and lower<=upper+1e-12
    return dict(zip(METRICS,(law.mean,registered,min(1.,legal+1e-12),
                             max(0.,lower-1e-12),min(1.,upper+1e-12)),strict=True))


def fold_capacities(state, widths, audit, budget):
    graph = coupling.neighbor_graph(state.stock,audit,budget)
    results = {}
    eligible_widths = {w for a,b in widths if b-a<=1 for w in (a,b)}
    probabilities = {}
    for width in sorted(eligible_widths):
        budget()
        values = {token:state.probabilities(w) for w,token in state.by_width[width]}
        for mode,law in enumerate(LAWS):
            probabilities[width,law] = coupling.distribution({w:z[mode] for w,z in values.items()})[0]
    for left_width,right_width in sorted(widths):
        budget()
        if right_width-left_width>1:
            results[(left_width,right_width)] = {law:dict.fromkeys(METRICS,0.) for law in LAWS}
            continue
        results[left_width,right_width] = {
            law:capacities(probabilities[left_width,law],probabilities[right_width,law],graph,audit)
            for law in LAWS}
    return results


def summarize(edges, observations, bounds, seed, audit):
    observed = {g:n/sum(edges[g].values()) for g,n in observations.items()}
    results = {}
    for mode,law in enumerate(LAWS):
        models = {}
        for offset,name in enumerate(METRICS):
            expected = {g:fsum(n*bounds[k][law][name] for k,n in keys.items())/sum(keys.values())
                        for g,keys in edges.items()}
            difference = {g:observed[g]-expected[g] for g in observed}
            gap = effects.effect(difference, seed+mode*len(METRICS)+offset, audit)[0]
            models[name] = dict(expected=fsum(expected.values())/len(expected), gap=gap)
        results[law] = models
    return results


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for view_index,(view,source) in enumerate(entries.items()):
        rows = spelling.project(source,audit,budget)
        words,labels = [None]*len(rows),[None]*len(rows)
        geo = [dict(locus=r['locus'],page=r['page'],group=r['group'],fold=r['fold'],role=r['role'],
                    width=len(r['word']),index=r['i']) for r in rows]
        training,states = {},{}
        disagreement = 0
        for held in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=held]
            query = [i for i,r in enumerate(rows) if r['fold']==held]
            assert not ({r['group'] for r in train}&{rows[i]['group'] for i in query})
            tuning = roles.tune(train,audit,budget)
            model = mix.MixtureLaw(train,audit)
            vocab = {w for z in source.values() if z['fold']!=held for w in z['tokens']}
            state = states[held] = labels_model.Conditioned(model,tuning[2]['weight'],vocab)
            for i in query:
                r = rows[i]
                words[i] = model.shared.convert(r['word'])
                labels[i] = words[i] not in state.stock
                disagreement += labels[i]!=r['novel']
            training[str(held)] = dict(tuning=tuning,query=len(query))
            checkpoint(dict(view=view,fold=held,query=len(query)))
        assert all(w is not None for w in words)
        opportunities = endpoints.edge_groups(geo,labels)
        observations, grouped_edges = {},{}
        widths = {f:set() for f in states}
        for group,(familiar,_) in opportunities.items():
            if familiar:
                counts = Counter()
                observations[group] = 0
                for i,j in familiar:
                    f = geo[i]['fold']
                    assert f==geo[j]['fold']
                    pair = tuple(sorted((len(words[i]),len(words[j]))))
                    counts[(f,*pair)] += 1
                    widths[f].add(pair)
                    observations[group] += spelling.one_edit(words[i],words[j],audit)
                grouped_edges[group] = counts
        n = sum(keys.total() for keys in grouped_edges.values())
        support = not disagreement and len(observations)>=20 and n>=200
        bounds = {}
        if support:
            for f,context in widths.items():
                bounds.update({(f,*pair):z for pair,z in fold_capacities(states[f],context,audit,budget).items()})
                checkpoint(dict(view=view,capacity_fold=f,contexts=len(context)))
        results = summarize(grouped_edges,observations,bounds,1890000+100*view_index,audit) if support else {}
        views[view] = dict(support=support,training=training,label_disagreement=disagreement,
                          geometry_sha=sha256(encode(geo)).hexdigest(),groups=len(observations),edges=n,
                          observed=fsum(observations[g]/keys.total() for g,keys in grouped_edges.items())/len(observations)
                                   if observations else None,
                          observed_counts={g:[observations[g],keys.total()] for g,keys in grouped_edges.items()},
                          models=results,width_bounds={','.join(map(str,key)):z for key,z in sorted(bounds.items())})
    supported = all(z['support'] for z in views.values())
    panels = [panel for z in views.values() for panel in z['models'].values()]
    def all_clear(metric,direction):
        return supported and all(direction*p[metric]['gap']['mean']>MARGIN and
            min(direction*x for x in p[metric]['gap']['range'])>0 and
            min(direction*x for x in p[metric]['gap']['deletion'])>0 for p in panels)
    centered_fails = all_clear('centered_upper',1)
    registered_fails = all_clear('registered_upper',1)
    feasible = all_clear('all_couplings_lower',-1)
    impossible = all_clear('all_couplings_upper',1)
    status = ('UNASSESSABLE' if not supported else 'FIXED_MARGINALS_EXCLUDED' if impossible else
              'CENTERED_EXCLUDED_WIDER_FEASIBLE' if centered_fails and feasible else
              'CENTERED_EXCLUDED_WIDER_OPEN' if centered_fails else 'OPEN')
    return dict(outcome='FAMILIAR_EDIT_CAPACITY_'+status, decision=dict(status=status,
                centered_excluded=centered_fails, registered_excluded=registered_fails,
                wider_feasible=feasible, wider_excluded=impossible),
                views=views,source_policy_counts=policy)


def qualify():
    endpoints.qualify()
    # Uniform bipartite matching: independence .5, perfect pair coupling 1.
    a,b,c,d = [(i,) for i in range(4)]
    graph = {a:(c,),b:(d,),c:(a,),d:(b,)}
    for audit in (False,True):
        z = capacities({a:.5,b:.5},{c:.5,d:.5},graph,audit)
        assert abs(z['iid']-.5)<1e-12 and abs(z['registered_upper']-.975)<1e-12
        assert z['centered_upper']==z['all_couplings_upper']==1.
        assert z['all_couplings_lower']>.999999
        # With no edit edges even fully dependent words cannot match the target.
        z = capacities({a:.7,b:.3},{c:.25,d:.75},dict.fromkeys(graph,()),audit)
        assert max(z.values())<=1e-12
        # One rare compatible right word is a bottleneck regardless of row mass.
        z = capacities({a:.7,b:.3},{c:.25,d:.75},{a:(c,),b:(),c:(a,),d:()},audit)
        assert abs(z['all_couplings_lower']-.25)<1e-11
        assert abs(z['all_couplings_upper']-.25)<1e-11
        assert z['iid']<z['centered_upper']<=z['all_couplings_upper']+1e-12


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
            assert p['support'] and p['width_bounds'] and p['edges']>=200
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['matching, empty graph and bottleneck capacities','independent centered slope calculations','both full-size invented phases']))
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
