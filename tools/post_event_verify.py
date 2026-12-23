"""Reconstruct new-output scores, reserve estimates, draws and inference only."""
import argparse,gzip,hashlib,json,os,subprocess,sys,time
from pathlib import Path
from math import isfinite,log
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));START=time.perf_counter()
from tools import post_event_runner as io,post_event_study as study
from tools import post_event_identity as model,post_event_assessment as assessment

def check(data,packet,shape,generation_rows):
    assert data['source_role']==io.ROLE and data['protected_access'] is False
    assert data['original_model_parameters_changed']==0 and data['new_free_scalars']==20 and data['true_query_category_given'] is False
    assert data['global_parameters_unchanged_after_query'] and data['generation_cohorts']==19 and data['models']==list(model.MODELS)
    frames=data['original_frames'];matched,disposition=study.common.match_locations(frames,shape['split'],shape['folds'],True)
    assert frames==packet['original_full_TRAIN_frames'] and disposition==data['matching_disposition']==packet['matching_disposition']
    assert {v:model.old.base.digest(rs) for v,rs in matched.items()}==data['matched_record_digests']
    assert data['reserve_fits']==packet['post_event_identity_fits'] and packet['post_event_weights_sealed_before_queries'] and packet['post_event_new_free_scalars']==20
    for v in study.VIEWS:
        for f in range(5):
            learned=data['reserve_fits'][v][str(f)];reserve=[r for r in matched[v] if r['fold']==(f+1)%5]
            assert learned['records_sha256']==model.old.base.digest(reserve)
            assert learned['support']['groups']==len({r['group'] for r in reserve}) and learned['support']['words']==sum(len(r['text'].split(' ')) for r in reserve)
            identities=[[r['page'],r['locus'],j,r['group']] for r in reserve for j in range(len(r['text'].split(' ')))]
            assert learned['event_identity_sha256']==model.old.base.digest(identities)
            vectors=[np.array([-np.inf if x is None else x for x in row]) for row in learned['component_logs']]
            refit=model.fit_weights([dict(weight=x) for x in learned['case_weights']],vectors,'TWO_SCALE')
            assert io.compare(refit['weights'],learned['weights'])[0]<1e-12 and io.compare(refit['trace'],learned['trace'])[0]<1e-8
            expected_weights=[1000/learned['equal_group_word_denominators'][r['group']] for r in reserve for _ in r['text'].split(' ')]
            assert expected_weights==learned['case_weights']
    books={};words_total=0
    for fv in study.VIEWS:
        for ov in study.VIEWS:
            key=fv+'__'+ov;book=data['panels'][key]
            assert set(book)==set(data['common_groups'])
            for g,row in book.items():
                rs=[r for r in matched[ov] if r['group']==g];f=shape['folds'][g];saved=packet['models'][fv][str(f)];stock=frozenset(saved['stock']);weights=data['reserve_fits'][fv][str(f)]['weights']
                expected=[(r['locus'],j,w) for r in rs for j,w in enumerate(r['text'].split(' '))]
                assert len(row['words'])==len(expected) and row['records']==len(rs)
                for word,(locus,pos,text) in zip(row['words'],expected):
                    assert word['locus']==locus and word['position']==pos and word['width']==len(text) and word['unfamiliar']==(text not in stock)
                    logs=np.array([-np.inf if x is None else x for x in word['post_components']])
                    assert len(word['scores'])==3 and all(isfinite(x) and x<=1e-8 for x in word['scores'])
                    assert abs(logs[0]/log(2)-word['scores'][1])<1e-10
                    assert abs(model.log_mixture(logs,weights)/log(2)-word['scores'][2])<1e-10
                assert assessment.moments(rs,[r['text'] for r in rs],stock,True)==row['observed']
                books[(key,g)]=(rs,stock,row);words_total+=len(expected)
    seen=set();drawn=0
    for identity in generation_rows:
        key,g,m,d=(identity[x] for x in ('cell','group','model','draw'));tag=(key,g,m,d)
        assert tag not in seen and m in model.MODELS and type(d)==int and 0<=d<19;seen.add(tag)
        rs,stock,row=books[(key,g)];fv,ov=key.split('__');fi=study.VIEWS.index(fv);oi=study.VIEWS.index(ov);gi=sorted(data['common_groups']).index(g);mi=model.MODELS.index(m)
        expected_seed=224100000+1000000*fi+100000*oi+10000*mi+100*gi+d
        assert identity['seed']==expected_seed==row['generation'][m][d]['seed']
        assert hashlib.sha256(io.encode(identity)).hexdigest()==row['generation'][m][d]['generated_record_sha256']
        counted=assessment.moments(rs,identity['texts'],stock,True)
        assert counted==row['generation'][m][d]['moments'] and identity['operation_counts']==row['generation'][m][d]['operation_counts']
        n=sum(len(t.split(' ')) for t in identity['texts']);drawn+=n
        assert sum(identity['operation_counts'].get('operation_'+str(i),0) for i in range(3))==n and identity['operation_counts']['fallbacks']<=n
    assert len(seen)==4*43*3*19 and drawn==words_total*3*19==data['new_generation_words']
    rebuilt={k:assessment.assess(book,True) for k,book in data['panels'].items()}
    delta=io.compare(rebuilt,data['assessment']);assert assessment.verdict(rebuilt)==data['outcome']
    return dict(assessment_maximum_delta=delta,generated_records=len(seen),generated_words=drawn,forecast_words=words_total,reserve_estimates_reconstructed=True,all_generated_words_and_widths_recounted=True,original_density_recomputed=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);a=p.parse_args();spec=io.load(a.spec)
    sources,order,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit'];freeze=pr['freeze_commit']
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+a.spec],cwd=ROOT)).hexdigest()==io.digest(a.spec)
    admitted=set();hashing=set();io.install_guard(a.spec,directory,admitted,hashing);io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0))
    try:
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==3 and receipt['protected_source_admissions']==0
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        values=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.metadata_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush();admitted.add(io.resolved(path))
                try:values.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=values[0] if spec['owned'] else dict(split=values[0],folds=values[1]['folds'])
        packets=[]
        for phase,receipt in (('producer',pr),('auditor',ar)):
            path=out+'/'+phase+'_models.json.gz';packets.append(io.read_archive(path,receipt['outputs'][path]))
        modeldelta=io.compare(*packets);data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz'])
        def rows():
            size=0
            with gzip.open(io.resolved(out+'/producer_generations.jsonl.gz'),'rb') as f:
                for line in f:
                    size+=len(line);assert size<64*1024**2;assert time.perf_counter()-START<io.HARD_SECONDS
                    yield json.loads(line)
        checked=check(data,packets[0],shape,rows())
        from tools.prepare_unit_edit_reference import working_set
        peak=working_set();assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        result=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,original_source_file_admissions=0,protected_source_admissions=0,metadata_reads=io.metadata_paths(spec),maximum_model_delta=modeldelta,**checked)
        io.write(out+'/independent_verification.json',result);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()));print(json.dumps(result),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),original_source_file_admissions=0,seconds=time.perf_counter()-START));raise
if __name__=='__main__':main()
