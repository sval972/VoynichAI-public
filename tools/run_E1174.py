"""Frozen complete native raw-row study; only newly derived TRAIN inputs."""
import sys,time,json,gzip,hashlib
from math import log
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1171 import load,write,sha,readgz
from tools.E1174_io import code_check,compile_base
from src.statistics import random_row_evaluation as e
from tools.E1174_native_budget import NativeBudget
REG='data/metadata/E1174_native_preregistration.json';OUT='results/E1174'
MODEL='results/E1174_preparation/TRAIN_models.json.gz';TEMPLATE='results/E1174_preparation/generator_templates.json'
VIEWS=('ZL_EVA','IT_EVA')
INPUTS=(MODEL,TEMPLATE,*(f'results/E1174_preparation/{v}/frame.json.gz' for v in VIEWS))

def check_line_precision(rows,models,budget=lambda:None):
    """Audit the protocol's tighter individual-line numerical tolerance."""
    prod=e.bases(models);audit=e.bases(models,True);engines={f:(e.RisingDensity(prod[f]),e.GammaDensity(audit[f])) for f in range(5)};maximum=0.
    for r in rows:
        f=r['fold'];a=e.u.extract(r['line'],prod[f].cap);b=e.counts(r['line'],audit[f].cap);assert a==b
        p=log(float(prod[f].first_prob[prod[f].alphabet.index(a['first'])]))+e.integrated(engines[f][0],a['counts'])
        q=log(float(audit[f].first_prob[audit[f].alphabet.index(b['first'])]))+e.integrated(engines[f][1],b['counts'])
        error=abs(p-q);assert error<=1e-9,(r['source_index'],error);maximum=max(maximum,error);budget()
    return dict(lines=len(rows),max_absolute_nats=maximum,tolerance=1e-9,independent_counts_and_densities=True)

def validate_frame(rows,templates,split,folds,models):
    seen=set();loci=set()
    for r in rows:
        assert r['analysis_role']=='train' and split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
        assert r['fold']==folds[r['group']] and r['fold'] in range(5)
        assert type(r['source_index'])is int and r['source_index'] not in seen and r['locus'] not in loci
        seen.add(r['source_index']);loci.add(r['locus'])
        assert r['K']==len(r['line'].split(' ')) and r['glyphs']==len(r['line'].replace(' ',''))
    assert [{k:r[k] for k in e.CORE} for r in rows]==templates
    assert all(sorted({r['group'] for r in rows if r['fold']==f})==models[str(f)]['query_groups'] for f in range(5))

def main(audit=False):
    start=time.monotonic();phase='auditor' if audit else 'producer';reg=load(REG);code_check(reg['bindings'])
    assert reg['stage']=='COMPLETE_NATIVE' and set(reg['sources'])==set(INPUTS) and reg['passes_per_file']==dict(producer=1,auditor=1)
    assert load('results/E1174_cost/qualification.json')['status']=='READY'
    meter=NativeBudget(R,OUT,start);meter.write(f'{OUT}/{phase}_started.json',dict(stage=reg['stage'],sources=reg['sources'],one_pass_reserved_each=True,no_original_sources_or_nested_bindings=True,unused_slots_retired_on_failure=True))
    seen=set()
    def read(p):
        if p not in reg['sources'] or p in seen:raise PermissionError('No unlisted/repeated native input pass')
        seen.add(p);b=(R/p).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==reg['sources'][p]
        raw=gzip.decompress(b) if p.endswith('.gz') else b;assert len(raw)<=64*1024**2;return json.loads(raw)
    def budget():
        meter.check()
    def output(path,packet,z=True):
        if audit:
            e.near(packet,readgz(f'{OUT}/v1/{path}') if z else load(f'{OUT}/v1/{path}'),path)
            meter.write(f'{OUT}/audit_replay/{path}',packet,z)
        else:meter.write(f'{OUT}/v1/{path}',packet,z)
        budget()
    try:
        models=read(MODEL);templates=read(TEMPLATE);frames={v:read(f'results/E1174_preparation/{v}/frame.json.gz') for v in VIEWS}
        assert models['parameter_only'] and not templates['query_K_glyphs_firstword_or_strings_present']
        split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds'];predictions={};observed={};draws={};bb={}
        for view in VIEWS:
            validate_frame(frames[view],templates['views'][view],split,folds,models['views'][view]);bb[view]=e.bases(models['views'][view],audit)
            for f,base in bb[view].items():
                assert compile_base(base)=={k:models['views'][view][str(f)][k] for k in ('snapshot','first_probabilities','first_cdf','first_denominator','rows')};budget()
        if audit:meter.write(f'{OUT}/line_precision_audit.json',{v:check_line_precision(frames[v],models['views'][v],budget) for v in VIEWS})
        for vi,view in enumerate(VIEWS):
            def checkpoint(kind,packet):
                ix=packet['fold'] if kind=='fold' else packet['first_rep'];output(f'{view}/density_checkpoints/{kind}_{ix}.json.gz',packet)
            predictions[view]=e.score_view(frames[view],models['views'][view],11740000+vi,audit,2000,budget,checkpoint)
            output(f'{view}/density.json.gz',predictions[view]);observed[view]=e.stats(frames[view],audit);output(f'{view}/observed_features.json.gz',observed[view]);draws[view]={}
            print(phase,view,'complete density',predictions[view]['comparisons'],'seconds',round(time.monotonic()-start,2),flush=True)
            for mode in ('GLOBAL','GROUP'):
                draws[view][mode]=[]
                for rep in range(39):
                    def savefold(packet):output(f'{view}/{mode}/{rep}/fold_{packet["state"]["fold"]}.json.gz',packet)
                    packet=e.generate(templates['views'][view],models['views'][view],vi,rep,mode,audit,budget,0,bb[view],savefold)
                    features=e.stats(packet['records'],audit);output(f'{view}/{mode}/{rep}/features.json.gz',features);draws[view][mode].append(features)
                    if (rep+1)%10==0 or rep==38:print(phase,view,mode,'cohorts',rep+1,'seconds',round(time.monotonic()-start,2),flush=True)
        coverage=all(observed[v]['coverage']['ready'] and all(c['coverage']['ready'] for m in draws[v].values() for c in m) for v in VIEWS)
        comparisons={v:{m:e.compare(observed[v],cs) for m,cs in draws[v].items()} for v in VIEWS} if coverage else {}
        outcome=e.decision(predictions,{v:c['GROUP'] for v,c in comparisons.items()},coverage)
        summary=dict(outcome=outcome,coverage_ready=coverage,predictive_comparisons={v:p['comparisons'] for v,p in predictions.items()},joint_comparisons=comparisons,original_lines={v:len(rr) for v,rr in frames.items()},generated_cohorts=156,generated_lines=78*sum(map(len,frames.values())),all_original_lines_groups_and_generated_draws_kept=True,fixed_fit_adaptive_TRAIN=True)
        output('summary.json',summary,False)
        receipt=dict(outcome=outcome,seconds=time.monotonic()-start,native_derived_inputs_read=len(seen),original_source_reads=0,generated_cohorts=156,generated_lines=summary['generated_lines'])
        if audit:meter.write(f'{OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            meter.write(f'{OUT}/complete.json',receipt);meter.write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/OUT/'v1').rglob('*') if p.is_file()}))
        meter.verify();print('E1174',phase,outcome,flush=True)
    except BaseException as ex:
        write(f'{OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,original_partial=True,derived_inputs_consumed=sorted(seen),remaining_passes_retired=True,no_rerun_or_partial_completion=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
