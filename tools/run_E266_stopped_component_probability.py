from pathlib import Path
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from src.statistics.stopped_component_probability import StoppedComponentProbability as Model, posterior
from tools.E266_control_spec import PROFILES,BOOK,KEYS,RHOS,OBSERVATIONS,DUP_ROWS,DUP_BOOK,encode

o=Path('results/E266/v1');reg=load('data/metadata/E266_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();cases=[];queries=[];kernels=[];frontiers=[]
for rho in RHOS:
    models=[(label,key,Model(rows,BOOK,rho,key)) for label,rows in PROFILES.items() for key in KEYS]
    for label,key,m in models:
        for ctx in m.rows:
            row=m.kernel(ctx);mass=sum(r[-1] for r in row);assert mass==1;kernels.append(dict(profile=label,key=key,rho=rho,context=ctx,mass=mass,kernel=row))
        f=m.stopped_frontier(6);assert all(r['combined']==1 for r in f);frontiers.append(dict(profile=label,key=key,rho=rho,rows=f))
    for x in OBSERVATIONS:
        q=posterior(models,x); assert sum(r['posterior'] for r in q['entries'])==1
        queries.append(dict(observed=x,rho=rho,posterior=q))
        for label,key,m in models:cases.append(dict(profile=label,key=key,rho=rho,observed=x,analysis=m.analyze(x)))
        dump(o/'progress.json',dict(cases=len(cases),queries=len(queries),seconds=time.perf_counter()-begin))
        if time.perf_counter()-begin>600:savegz(o/'incomplete_cases.jsonl.gz',encode(cases));dump(o/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
dup=Model(DUP_ROWS,DUP_BOOK,F(1));diagnostic=dict(analysis=dup.analyze('xx'),text_masses={t:dup.joint_text_probability('xx',t) for t in ('a','b')})
assert diagnostic['analysis']['evidence']==F(4,25) and diagnostic['analysis']['viterbi_text']=='b' and diagnostic['text_masses']['a']==F(1,10)
renamed=all(sum(r['analysis']['evidence'] for r in q['posterior']['entries'] if r['label']=='A')==sum(r['analysis']['evidence'] for r in q['posterior']['entries'] if r['label']=='RENAMED_A') for q in queries)
assert (len(cases),len(queries),len(kernels),len(frontiers))==(558,93,54,18)
savegz(o/'cases.jsonl.gz',encode(cases));savegz(o/'posterior_queries.jsonl.gz',encode(queries));dump(o/'kernel_rows.json',encode(kernels));dump(o/'frontier_mass.json',encode(frontiers));dump(o/'duplicate_diagnostic.json',encode(diagnostic))
dump(o/'summary.json',dict(cases=len(cases),posterior_queries=len(queries),kernel_rows=len(kernels),frontier_records=108,renamed_key_marginalized_evidence_equal=renamed,duplicate_path_string_modes_disagree=True,no_true_length_input=True,no_native_or_finite_deck_likelihood_claim=True,predictions=dict(exact_probability_audit_pending=True,renamed_evidence_equal=renamed,duplicate_disagreement=True)))
dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json'))
