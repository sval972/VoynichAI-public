"""New static successor tables, complete forecasts and posterior-matched control."""
import sys,time,math
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1176_io as io
from src.statistics import lexical_successor as prod
from tools import lexical_successor_oracle as other

def evaluate(frames,bundle,fit_groups,engine,output,budget=lambda:None,progress=lambda active:None):
    fitted={};readiness={};configs=[]
    for view,rows in frames.items():
        models=bundle[view];assert len(models)==5 and {f['fold'] for f in models}==set(range(5));rr=[];seen_positions=0;seen_groups=set()
        for f in sorted(models,key=lambda f:f['fold']):
            fold=f['fold'];allowed=set(fit_groups[view][str(fold)]);query={r['group'] for r in rows if r['fold']==fold};assert not query&allowed and {r['group'] for r in rows if r['fold']!=fold}<=allowed
            table=engine.fit(rows,allowed,fold);fitted[view,fold]=table
            ready=dict(fold=fold,fit_pairs=sum(table.nt.values()),predecessor_role_rows=len(table.pairs));ready['ready']=ready['fit_pairs']>=1000 and ready['predecessor_role_rows']>=100;rr.append(ready)
            output(f'{view}/fit_fold{fold}.json.gz',dict(table=table.snapshot(),declared_fit_groups=sorted(allowed),query_groups=sorted(query),readiness=ready))
            for r in rows:
                if r['fold']!=fold:continue
                ws=r['line'].split(' ')
                for i,u in enumerate(ws[:-1]):
                    role='LAST' if i+2==len(ws) else 'BODY'
                    if table.np.get((role,u),0)>0:seen_positions+=1;seen_groups.add(r['group'])
            budget()
        readiness[view]=dict(folds=rr,seen_predecessor_positions=seen_positions,seen_predecessor_groups=sorted(seen_groups),ready=all(x['ready'] for x in rr) and seen_positions>=100 and len(seen_groups)>=10)
    output('readiness.json.gz',readiness)
    if not all(r['ready'] for r in readiness.values()):return dict(outcome='UNASSESSABLE_LEXICAL_SUCCESSOR_SUPPORT',readiness=readiness,configurations=[])
    for vi,view in enumerate(('ZL_EVA','IT_EVA')):
        rows=frames[view];groups=[]
        for f in sorted(bundle[view],key=lambda f:f['fold']):
            fold=f['fold'];table=fitted[view,fold];before=table.snapshot();kernels=[engine.Kernel(f['profiles'][c],time.monotonic()+900) for c in ('A','B')];assert all(tuple(k.alphabet)==prod.ALPHABET for k in kernels)
            for group in sorted({r['group'] for r in rows if r['fold']==fold}):
                selected=sorted([r for r in rows if r['group']==group],key=lambda r:r['source_index']);state=engine.State(table,kernels,f['prior_A']);ledger=[];terms={m:[] for m in ('FREQUENCY','LEXICAL','FIRST_MATCHED','FULL')};active=dict(configuration=view,fold=fold,group=group,word_records=ledger);progress(active)
                for r in selected:
                    ws=r['line'].split(' ');previous=None
                    for i,w in enumerate(ws):
                        rec=state.predict(w,len(ws)-i,previous);rec.update({k:r[k] for k in ('source_index','locus','page','group','fold')});rec['index']=i;ledger.append(rec)
                        for mode,value in rec['logp'].items():terms[mode].append(value)
                        state.observe(rec);previous=w
                        if len(ledger)%100==0:budget()
                logs={m:math.fsum(vs) for m,vs in terms.items()};direct=state.joint_logs();residual={m:logs[m]-value for m,value in direct.items()};assert max(map(abs,residual.values()))<=1e-8
                gains={f'LEXICAL_over_{m}':(logs['LEXICAL']-logs[m])/math.log(2) for m in ('FREQUENCY','FIRST_MATCHED','FULL')};W=sum(r['K'] for r in selected)
                record=dict(group=group,fold=fold,lines=len(selected),words=W,noninitial_words=W-len(selected),source_indices=[r['source_index'] for r in selected],logp=logs,direct_latent_logp=direct,direct_telescoping_residual=residual,component_totals=state.products,gains_bits=gains,first_word_body_gain_max_abs=max(abs(r['logp']['LEXICAL']-r['logp']['FIRST_MATCHED']) for r in ledger if r['index']==0),unseen_predecessor_targets=sum(r['successor_total']==0 and r['index']>0 for r in ledger),word_records=ledger)
                output(f'{view}/group_{group}.json.gz',record);groups.append({k:v for k,v in record.items() if k!='word_records'});progress(None);budget()
            assert table.snapshot()==before,'No evaluation count updates';del kernels
            print(engine.__name__,view,'fold',fold,'groups',len(groups),'complete',flush=True)
        groups.sort(key=lambda g:g['group']);b=engine.bootstrap(groups,1176000+vi);output(f'{view}/bootstrap.json.gz',b);configs.append(dict(configuration=view,groups=len(groups),words=sum(g['words'] for g in groups),summary=b['summary']))
    return dict(outcome=prod.decision(configs),readiness=readiness,configurations=configs,conditional_on_original_K=True,no_query_count_updates=True,full_initial_vector_and_LEXICAL_posterior_matched=True,new_A_B_profile_fit=False)

def main(audit=False):
    start=time.monotonic();reg=io.authorize();phase='auditor' if audit else 'producer';reader=None;active=None;out=io.OUT
    if audit:io.check(io.load(f'{out}/production_freeze.json')['bindings'])
    def budget():assert time.monotonic()-start<900 and sum(p.stat().st_size for p in (R/out).rglob('*') if p.is_file())<128*1024**2,'Frozen phase/output cap'
    def output(p,x):
        target=f'{out}/v1/{p}'
        if audit:io.near(x,io.readgz(target),p)
        else:io.write(target,x,True)
        budget()
    def progress(x):
        nonlocal active
        active=x
    try:
        reader=io.Reader(phase,reg);packet=reader.read(io.MODEL);bundle=packet['models'];frames={v:reader.read(f'results/E1165/v1/{v}/frame.json.gz') for v in io.VIEWS};split=io.load('data/metadata/folio_split.json');folds=io.load('data/metadata/E005_development_folds.json')['folds'];supports={v:io.validate_frame(rows,split,folds,prod.ALPHABET) for v,rows in frames.items()}
        assert supports=={'ZL_EVA':dict(lines=682,groups=43,words=5682),'IT_EVA':dict(lines=1575,groups=45,words=14251)};output('source_support.json.gz',supports)
        summary=evaluate(frames,bundle,reg['fit_groups'],other if audit else prod,output,budget,progress);output('summary.json.gz',summary);receipt=dict(outcome=summary['outcome'],seconds=time.monotonic()-start,named_sources=len(reader.seen),decoded_bytes=reader.total,original_lines=2257,words=19933)
        if audit:io.write(f'{out}/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(f'{out}/complete.json',receipt);io.write(f'{out}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/out/'v1').rglob('*') if p.is_file()}))
        print('E1176',phase,summary['outcome'],flush=True)
    except BaseException as ex:
        if active:io.write(f'{out}/{phase}_original_active_partial.json.gz',active,True)
        io.write(f'{out}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),original_partial=True,sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True,seconds=time.monotonic()-start));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
