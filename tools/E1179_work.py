"""Standing-authorized projection transport; no protected I/O before freeze."""
import sys,time,math,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1179_io as io,E1179_oracle as independent
from src.statistics import tail_space_transport as prod
from src.statistics.tail_hidden_spaces import Projector
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from tools.E1178_work import validate_models
from src.statistics.shared_count_transport import readiness
from fractions import Fraction

def evaluate(models,streams,scope,split,audit,output,budget,progress):
    validate_models(models);frozen=hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest();engine=independent if audit else prod;rows_by_view={};ready=[];configs=[]
    for view in io.VIEWS:
        assert [f['fold'] for f in models[view]]==list(range(5)) and all(Fraction(f['mu'])>0 for f in models[view]);rows=engine.project(streams[view],scope,split,io.ALPHABET);rows_by_view[view]=rows;output(f'{view}/projected.json.gz',rows);r=readiness(rows,scope['groups']);r['ready']=r['ready'] and r['nonempty_groups']==17;ready.append(dict(view=view,**r));budget()
    output('readiness.json.gz',ready)
    if not all(r['ready'] for r in ready):return dict(outcome='UNASSESSABLE_SUPPORT',readiness=ready,configurations=[],protected_reused_not_pristine=True)
    for vi,view in enumerate(io.VIEWS):
        folds=models[view];projectors={}
        for f in folds:
            j=f['fold'];projectors[j]={}
            for m in prod.MODELS:
                projectors[j][m]={}
                for c in ('A','B'):
                    law=(LineOracle(f['profiles'][c]) if m=='FULL_PROFILE' else TiltOracle(f['global_snapshot'],f['bias_fits'][c])) if audit else (FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]));cls=independent.Projector if audit else Projector;projectors[j][m][c]=cls(law,f['kernels']['models'][m][c])
        bygroup={g:[] for g in scope['groups']}
        for row in rows_by_view[view]:
            rec=dict(**row,component_log_probabilities={},component_records={});progress(dict(view=view,active_line=rec));G=row['G_tail'];K=row['K']
            for f in folds:
                j=f['fold'];rec['component_log_probabilities'][str(j)]={};rec['component_records'][str(j)]={}
                for m in prod.MODELS:
                    rec['component_log_probabilities'][str(j)][m]={};rec['component_records'][str(j)][m]={}
                    for c in ('A','B'):
                        z=projectors[j][m][c].score(G,K,f['kernels']['models'][m][c]['word_count_log_probabilities'][K]);rec['component_records'][str(j)][m][c]=z;rec['component_log_probabilities'][str(j)][m][c]=z['conditional_G_log_probability']
            output(f'{view}/line_{row["source_index"]}.json.gz',rec);bygroup[row['group']].append({k:v for k,v in rec.items() if k!='component_records'});progress(None);budget()
        groups=[]
        for g,rs in sorted(bygroup.items()):
            z=engine.evaluate_group(rs,folds);record=dict(group=g,lines=len(rs),glyphs=sum(r['observed_glyphs'] for r in rs),words=sum(r['K'] for r in rs),source_indices=[r['source_index'] for r in rs],**z);output(f'{view}/group_{g}.json.gz',record);groups.append(record);budget()
        b=engine.bootstrap(groups,1179000+vi);output(f'{view}/bootstrap.json.gz',b);configs.append(dict(view=view,lines=len(rows_by_view[view]),groups=len(groups),observed_glyphs=sum(g['glyphs'] for g in groups),summary=b['summary']));del projectors;print('E1179',view,'complete',flush=True)
    assert hashlib.sha256(json.dumps(models,sort_keys=True).encode()).hexdigest()==frozen
    return dict(outcome=prod.decision([c['summary'] for c in configs]),configurations=configs,readiness=ready,newfit=False,firstword_integrated=True,all_tail_spaces_hidden=True,counts_inside_fold_mixture=True,conditional_and_joint_gain_identical=True,protected_reused_not_pristine=True)

def main(audit=False):
    reg=io.authorize();phase='auditor' if audit else 'producer';start=time.monotonic();reader=None;active=None
    if audit:io.check(io.load(f'{io.OUT}/production_freeze.json')['bindings'])
    charged=16*1024**2+sum(p.stat().st_size for p in (R/io.OUT).rglob('*') if p.is_file())
    def budget():assert time.monotonic()-start<900 and charged<128*1024**2
    def output(path,obj):
        nonlocal charged
        target=f'{io.OUT}/v1/{path}'
        if audit:io.near(obj,io.readgz(target),path)
        else:io.write(target,obj,True);charged+=(R/target).stat().st_size
        budget()
    def progress(obj):
        nonlocal active
        active=obj
    try:
        reader=io.Reader(phase,reg);models=reader.model();split=io.load('data/metadata/folio_split.json');assert all(split[g]['split']=='validation' for g in reg['groups']);summary=evaluate(models,{v:reader.lines(v) for v in io.VIEWS},reg,split,audit,output,budget,progress);output('summary.json.gz',summary);receipt=dict(outcome=summary['outcome'],seconds=time.monotonic()-start,sources_read=sorted(reader.seen),decoded_bytes=reader.total,old_scopes_unchanged=True)
        if audit:io.write(f'{io.OUT}/audit.json',dict(audit='PASS',**receipt))
        else:
            io.write(f'{io.OUT}/complete.json',receipt);io.write(f'{io.OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in (R/io.OUT/'v1').rglob('*') if p.is_file()}))
        print('E1179',phase,summary['outcome'],flush=True)
    except BaseException as ex:
        if active:io.write(f'{io.OUT}/{phase}_original_active_partial.json.gz',active,True)
        io.write(f'{io.OUT}/{phase}_original_failure.json',dict(type=type(ex).__name__,message=str(ex),seconds=time.monotonic()-start,sources_read=[] if reader is None else sorted(reader.seen),original_partial=True,unused_passes_retired=True));raise
if __name__=='__main__':main('--audit'in sys.argv)
