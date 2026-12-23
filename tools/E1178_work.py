"""No refitting: exact query-space marginalization with original count laws."""
import sys,time,math,json,hashlib
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1178_io as io,E1178_oracle as oracle
from src.statistics import tail_hidden_spaces as prod
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.continuous_line import logsum
MODELS=prod.MODELS

def validate_models(models):
    for view in io.VIEWS:
        assert len(models[view])==5 and {f['fold'] for f in models[view]}==set(range(5))
        for f in models[view]:
            assert 0<float(Fraction(f['prior_A']))<1
            assert tuple(u for u in f['global_snapshot']['alphabet'] if u!=' ')==io.ALPHABET
            for c in ('A','B'):assert tuple(u for u in f['profiles'][c]['alphabet'] if u!=' ')==io.ALPHABET
            for m in MODELS:
                for c in ('A','B'):
                    k=f['kernels']['models'][m][c];logs=k['word_count_log_probabilities']
                    assert tuple(k['glyphs'])==io.ALPHABET and k['maximum_word_count']==64 and len(logs)==65 and logs[0]is None and all(math.isfinite(x) and x<0 for x in logs[1:])

def evaluate(frames,models,fit_groups,audit,output,budget,progress):
    validate_models(models);frozen=hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest();engine=oracle if audit else prod;configs=[]
    for vi,view in enumerate(io.VIEWS):
        rows=frames[view];groups=[]
        for f in sorted(models[view],key=lambda x:x['fold']):
            fold=f['fold'];allowed=set(fit_groups[view][str(fold)]);query={r['group'] for r in rows if r['fold']==fold};assert not allowed&query and {r['group'] for r in rows if r['fold']!=fold}<=allowed
            laws={m:{c:((LineOracle(f['profiles'][c]) if m=='FULL_PROFILE' else TiltOracle(f['global_snapshot'],f['bias_fits'][c])) if audit else (FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]))) for c in ('A','B')} for m in MODELS}
            projectors={m:{c:engine.Projector(laws[m][c],f['kernels']['models'][m][c]) for c in ('A','B')} for m in MODELS}
            prior=float(Fraction(f['prior_A']));logprior=[math.log(prior),math.log1p(-prior)]
            for group in sorted(query):
                selected=sorted([r for r in rows if r['group']==group],key=lambda r:r['source_index']);totals={m:[0.,0.] for m in MODELS};filters={m:logprior[:] for m in MODELS};sequential={m:[] for m in MODELS};line_refs=[];active=dict(view=view,group=group,line_records=[]);progress(active)
                for r in selected:
                    G=r['line'].split(' ',1)[1].replace(' ','');K=r['K'];rec={k:r[k] for k in ('source_index','locus','page','group','fold','K')};rec['glyphs']=len(G);rec['G_tail']=G;rec['models']={};active['line_records'][:]=[rec]
                    for m in MODELS:
                        parts={};rec['models'][m]=dict(components=parts)
                        for c in ('A','B'):parts[c]=projectors[m][c].score(G,K,f['kernels']['models'][m][c]['word_count_log_probabilities'][K])
                        terms=[parts[c]['conditional_G_log_probability'] for c in ('A','B')];before=filters[m][:];lp=logsum(before[i]+terms[i] for i in (0,1));filters[m]=[before[i]+terms[i]-lp for i in (0,1)]
                        for i in (0,1):totals[m][i]+=terms[i]
                        sequential[m].append(lp);rec['models'][m]=dict(components=parts,filter_log_before=before,forecast_log_probability=lp)
                    path=f'{view}/line_{r["source_index"]}.json.gz';output(path,rec);line_refs.append(path);active['line_records'].clear();budget()
                joint={m:logsum(logprior[i]+totals[m][i] for i in (0,1)) for m in MODELS};residual={m:math.fsum(sequential[m])-joint[m] for m in MODELS};assert max(map(abs,residual.values()))<=1e-8
                record=dict(group=group,fold=fold,lines=len(selected),glyphs=sum(len(r['line'].split(' ',1)[1].replace(' ','')) for r in selected),words=sum(r['K'] for r in selected),source_indices=[r['source_index'] for r in selected],line_records=line_refs,component_totals=totals,group_log_probabilities=joint,sequential_telescoping_residual=residual,gain_bits=(joint[MODELS[0]]-joint[MODELS[1]])/math.log(2))
                output(f'{view}/group_{group}.json.gz',record);groups.append(record);progress(None)
            del projectors,laws;print('E1178',view,'fold',fold,'complete',flush=True)
        groups.sort(key=lambda x:x['group']);b=engine.bootstrap(groups,1178000+vi);output(f'{view}/bootstrap.json.gz',b);configs.append(dict(view=view,groups=len(groups),lines=sum(g['lines'] for g in groups),glyphs=sum(g['glyphs'] for g in groups),words=sum(g['words'] for g in groups),summary=b['summary']))
    assert hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest()==frozen
    return dict(outcome=prod.decision([c['summary'] for c in configs]),configurations=configs,whole_firstword_hidden=True,all_query_tail_spaces_hidden=True,original_K_supplied=True,newfit=False,original_count_normalizers_reused=True,training_was_space_annotated=True,parameter_immutability_verified=True)

def main(audit=False):
    reg=io.authorize();phase='auditor' if audit else 'producer';reader=None;active=None;start=time.monotonic()
    if audit:io.check(io.load(f'{io.OUT}/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/io.OUT).rglob('*') if p.is_file())
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2
    def output(p,x):
        nonlocal charged
        target=f'{io.OUT}/v1/{p}'
        if audit:io.near(x,io.readgz(target),p)
        else:io.write(target,x,True);charged+=(R/target).stat().st_size
        budget()
    def progress(x):
        nonlocal active
        active=x
    try:
        reader=io.Reader(phase,reg);models=reader.read(io.MODEL)['models'];frames={v:reader.read(f'results/E1165/v1/{v}/frame.json.gz') for v in io.VIEWS};split=io.load('data/metadata/folio_split.json');folds=io.load('data/metadata/E005_development_folds.json')['folds'];support={v:io.validate_frame(rows,split,folds,io.ALPHABET) for v,rows in frames.items()};assert support=={'ZL_EVA':dict(lines=682,groups=43,words=5682),'IT_EVA':dict(lines=1575,groups=45,words=14251)};output('source_support.json.gz',support)
        summary=evaluate(frames,models,reg['fit_groups'],audit,output,budget,progress);output('summary.json.gz',summary);receipt=dict(outcome=summary['outcome'],seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total)
        if audit:io.write(f'{io.OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(f'{io.OUT}/complete.json',receipt);io.write(f'{io.OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/io.OUT/'v1').rglob('*') if p.is_file()}))
        print('E1178',phase,summary['outcome'],flush=True)
    except BaseException as ex:
        if active:io.write(f'{io.OUT}/{phase}_original_active_partial.json.gz',active,True)
        io.write(f'{io.OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),unused_passes_retired=True));raise
if __name__=='__main__':main('--audit'in sys.argv)
