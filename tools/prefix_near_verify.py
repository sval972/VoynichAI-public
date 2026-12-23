"""Output-only independent event counting and probability reconstruction."""
import argparse,hashlib,json,os,subprocess,sys,time
from collections import Counter
from math import comb,exp,fsum,log
from pathlib import Path
import numpy as np
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import prefix_near_runner as io

def reconstruct(records,fit,budget):
    from tools import productive_profile_study as old
    from src.statistics.productive_profile_state import DirectProfileFilter
    letters=fit['prior'].alphabet[:-1];page=None;words=[];den=[0,0,0,0];previous=[]
    for r in records:
        if r['page']!=page:
            rows,memory=old.histories(fit,True,True);page=r['page'];previous=[]
            filters=[DirectProfileFilter(fit['mixture_prior']) for _ in range(3)]
        for row in rows:row.reset_context()
        filters[1].reset();tokens=r['text'].split(' ')
        den=[a+b for a,b in zip(den,[comb(len(tokens),2),comb(len(tokens),2),len(tokens)*len(previous),len(tokens)])]
        for j,target in enumerate(tokens):
            width=len(target);prefix=tokens[:j]
            laws=[old.reused.make_baseline(row,memory,fit,width,True) for row in rows]
            component=[]
            for law in laws:
                near=[]
                for donor in prefix:
                    if len(donor)!=width:continue
                    for c in letters:
                        for k in range(width):
                            if c!=donor[k]:near.append(exp(law.log_probability(donor[:k]+c+donor[k+1:])))
                component.append([fsum(near),fsum(exp(law.log_probability(d)) for d in prefix if len(d)==width),
                    fsum(exp(law.log_probability(d)) for d in previous if len(d)==width),law.kernel.fresh.adjusted(law.vocabulary_offset)[0]])
            filters[0].reset()
            expected=[[fsum(w*c[k] for w,c in zip(f.weights(),component[:2])) for k in range(4)] for f in filters]+[component[2]]
            observed=[sum(len(d)==width and sum(x!=y for x,y in zip(d,target))==1 for d in prefix),
                sum(d==target for d in prefix),sum(d==target for d in previous),int(target not in fit['stock'])]
            logs=[law.log_probability(target) for law in laws]
            scores=[f.observe(logs[:2])/log(2) for f in filters]+[logs[2]/log(2)]
            words.append(dict(locus=r['locus'],position=j,width=width,unfamiliar=bool(observed[3]),
                observed=observed,component_expectations=component,expected=expected,scores=scores))
            for row in rows:row.observe_word(target)
            memory.observe(target,j+1<len(tokens));budget()
        previous=tokens
    return words,den

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);args=p.parse_args();spec=io.load(args.spec)
    _,_,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    admitted=set();hashing=set();io.install_guard(args.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0));peak=0
    try:
        from tools import prefix_near_study as study
        from tools import profile_cell_study as cells
        from tools.internal_template_pure_helpers import indexed_counts
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==2
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        layout=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.layout_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush()
                admitted.add(io.resolved(path))
                try:layout.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=layout[0] if spec['owned'] else dict(split=layout[0],folds=layout[1]['folds'])
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz'])
        models=io.read_archive(out+'/producer_models.json.gz',pr['outputs'][out+'/producer_models.json.gz'])
        assert data['source_role']=='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR' and data['protected_access'] is False
        assert data['actual_target_characters_used_in_expectation'] is False and data['new_generation'] is False
        frames0={v:x['frames'] for v,x in data['views'].items()}
        frames,fits=cells.rebuild(study.parent(frames0),models,shape['split'],shape['folds'],spec['owned'],True,budget)
        maximum=[0.,'start'];totals=Counter(fits=10);rebuilt={};inherited=0.
        for vi,view in enumerate(study.old.VIEWS):
            book={}
            for group,row in data['views'][view]['book'].items():
                records=[r for r in frames[view] if r['group']==group];fit=fits[view][shape['folds'][group]]
                words,den=reconstruct(records,fit,budget);io.compare(words,row['words'],view+'/'+group+'/forecast',maximum)
                assert den==row['denominators'] and len(records)==row['records']
                counted=indexed_counts([r['text'] for r in records],fit['stock'])
                assert counted['same_width_pairs']==row['same_width_pairs'] and counted['near_pairs']==sum(w['observed'][0] for w in words)
                observed=study.old.base.moments(records,[r['text'] for r in records],fit['stock'],True);assert observed==row['observed']
                for w,prior in zip(words,row['original_cell_words']):
                    assert (w['locus'],w['position'],w['width'],w['unfamiliar'])==(prior['locus'],prior['position'],prior['width'],prior['unfamiliar'])
                    inherited=max(inherited,max(abs(a-b) for a,b in zip(w['scores'],prior['scores']['FULL'])))
                assert inherited<1e-8
                book[group]=dict(row,words=words);totals['records']+=len(records);totals['words']+=len(words)
            assessment=study.assess(book,vi,True);io.compare(assessment,data['views'][view]['assessment'],view+'/assessment',maximum)
            rebuilt[view]=dict(assessment=assessment)
        assert totals==dict(fits=10,records=2257,words=17676) and study.verdict(rebuilt)==data['outcome']
        io.compare(inherited,data['original_full_score_maximum_delta'],'inherited_scores',maximum);budget()
        receipt=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            original_source_file_admissions=0,layout_metadata_reads=io.layout_paths(spec),maximum_delta=maximum,totals=dict(totals),
            independent_event_and_denominator_recount=True,independent_occurrence_neighbor_sums=True,independent_scalar_Counter_priors=True,
            shared_helpers='QUALIFIED_HURDLE_DENSITIES,COUNTER_ROWS,DIRECT_FILTERS,FITTING_REBUILD,INFERENCE',new_generation=False)
        io.write(out+'/independent_verification.json',receipt);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()))
        print(json.dumps(receipt),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
