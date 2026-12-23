"""E1506 analysis adapted prospectively for frozen E1508 populations/seeds.
Original E1506 code and failed older studies remain unchanged.
"""
from collections import defaultdict
from math import fsum,log
from tools import E1505 as prior
from tools import E1506_math as core
base=prior.base
LAWS=('DIRECTED','REVERSIBLE','UNIFORM')

def evaluate(saved,audit,budget,checkpoint,population=(1009,7152)):
    views={};states=0
    assert sum(len(d['rows']) for d in saved['views'].values())==population[0]
    assert sum(sum(len(r['states']) for r in d['rows']) for d in saved['views'].values())==population[1]
    for vi,v in enumerate(base.VIEWS):
        d=saved['views'][v];flags=[f['flags'] for f in d['features']];groups={law:{} for law in LAWS};rows=[];err=0.;observed=defaultdict(lambda:[0]*5)
        assert len({r['source_index'] for r in d['rows']})==len(d['rows'])
        for row in d['rows']:
            budget.check();graph=core.old.Graph(row,flags,audit,budget=budget.check);states+=graph.states;assert states<=2000000
            assert graph.hash==row['graph']['hash'] and graph.states==row['graph']['states']
            assert [d['features'][s]['length'] for s in row['states']]==row['lengths']
            actual=[*core.old.uniform.parts(row['states'],flags,audit),len(row['states'])-1,1]
            assert actual==row['observed'];observed[row['group']]=[a+b for a,b in zip(observed[row['group']],actual,strict=True)]
            fit=d['fits'][str(row['fold'])];matrices=[core.old.matrices(fit['F'][z]) for z in ('A','B')]
            expectations={};norms={}
            for law in LAWS:
                if law=='UNIFORM':dist,z=core.distribution(graph,[[1.]*4 for _ in range(4)],audit,budget);norms[law]=[z]
                else:
                    parts=[core.distribution(graph,T[law],audit,budget) for T in matrices]
                    norms[law]=[z for dist,z in parts]
                    for z,certificate in zip(norms[law],row['partitions'][law],strict=True):err=max(err,abs(z-certificate['log_mass']))
                    dist=core.mix([x[0] for x in parts],[w+x[1] for w,x in zip(row['log_word_class_weights'],parts,strict=True)])
                expected=core.moments(dist);expectations[law]=expected;err=max(err,abs(expected-row['expected_current'][law]));assert err<=1e-10
                g=row['group'];groups[law][g]=core.convolve(groups[law].get(g,{0:0.}),dist,budget)
            record={k:row[k] for k in ('source_index','locus','page','group','fold','graph')};record.update(expectations=expectations,log_masses=norms)
            rows.append(record);checkpoint(dict(view=v,source_index=row['source_index'],group=row['group'],expected_current=expectations,certificate_error=err))
            del graph
        actual=d['observed']['groups'];assert dict(observed)==actual and all(set(xs)==set(actual) for xs in groups.values())
        group_records={};comparison=defaultdict(list)
        for g,obs in sorted(actual.items()):
            logs={law:groups[law][g][obs[2]] for law in LAWS}
            scores=[(logs['DIRECTED']-logs['REVERSIBLE'])/log(2),(logs['DIRECTED']-logs['UNIFORM'])/log(2),(logs['REVERSIBLE']-logs['UNIFORM'])/log(2)]
            comparison[g].append(dict(words=1,values=scores));predictions={}
            for law in LAWS:
                dist=groups[law][g];interval=core.interval(dist);mean=core.moments(dist)
                predictions[law]=dict(log_probability=logs[law],expected=mean,central95=interval,inside95=interval[0]<=obs[2]<=interval[1],distribution=[[c,p] for c,p in dist.items()])
            group_records[g]=dict(observed_current=obs[2],actual_junctions=obs[3],contrasts=scores,predictions=predictions)
        summaries=prior.aggregate_summary(comparison,audit,1508000+10000*vi)
        for j,key in enumerate(prior.METRICS):
            values=[r['contrasts'][j] for r in group_records.values()]
            summaries[key]['negative_groups']=sum(x < -1e-10 for x in values);summaries[key]['zero_groups']=sum(abs(x)<=1e-10 for x in values)
        calibration={}
        for law in LAWS:
            count=sum(r['predictions'][law]['inside95'] for r in group_records.values());mean=fsum(1000*r['predictions'][law]['expected']/r['actual_junctions'] for r in group_records.values())/len(group_records)
            calibration[law]=dict(inside95_groups=count,total_groups=len(group_records),expected_rate=mean,observed_rate=d['observed']['rate'],passes=count/len(group_records)>=.9 and abs(mean-d['observed']['rate'])<=5)
        views[v]=dict(rows=rows,groups=group_records,summaries=summaries,calibration=calibration,maximum_archived_numeric_error=err)
    def wins(metric,sign=1):return all(sign*d['summaries'][metric]['mean']>.1 and sign*d['summaries'][metric]['low' if sign==1 else 'high']>0 for d in views.values())
    winner='DIRECTED' if wins('directed_reversible') and wins('directed_uniform') else 'REVERSIBLE' if wins('directed_reversible',-1) and wins('reversible_uniform') else 'UNIFORM' if wins('directed_uniform',-1) and wins('reversible_uniform',-1) else None
    outcome=winner+('_CURRENT_COMPONENT_SUPPORTED' if all(d['calibration'][winner]['passes'] for d in views.values()) else '_CURRENT_COMPONENT_PREDICTIVE_ONLY') if winner else 'UNRESOLVED'
    return dict(outcome=outcome,winner=winner,views=views,summed_states=states)
