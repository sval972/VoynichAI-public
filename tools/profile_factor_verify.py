"""Rebuild crossed-factor output evidence, with no original corpus admission."""
import argparse,hashlib,json,os,subprocess,sys,time
from collections import Counter
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import profile_factor_runner as io


def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);args=p.parse_args();spec=io.load(args.spec)
    _,_,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    admitted=set();hashing=set();io.install_guard(args.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0));peak=0
    try:
        from tools import profile_factor_study as study
        from tools import profile_cell_study as cells
        from tools import productive_profile_study as old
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
            assert receipt['cohorts']==3344 and len(receipt['outputs'])==3346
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
        assert data['source_role']=='DERIVED_TRAIN_PROFILE_FACTOR_CROSSOVER' and data['protected_access'] is False
        assert data['target_cell_or_words_supplied_to_generation'] is False and data['original_parameters_changed'] is False
        assert data['forecast_not_new_prospective_evidence'] is True
        source=study.source_projection(data)
        frames,fits=cells.rebuild(cells.parent_from_output(source),models,shape['split'],shape['folds'],spec['owned'],True,budget)
        maximum=[0.,'start'];totals=Counter(fits=10);rebuilt={};inherited_delta=0.
        for vi,view in enumerate(study.VIEWS):
            book={}
            for group,row in data['views'][view]['book'].items():
                records=[r for r in frames[view] if r['group']==group];fit=fits[view][shape['folds'][group]]
                words=study.forecast(records,fit,True,budget);io.compare(words,row['words'],view+'/'+group+'/forecast',maximum)
                for word,prior in zip(words,row['original_cell_words']):
                    assert (word['locus'],word['position'],word['width'],word['unfamiliar'])==(prior['locus'],prior['position'],prior['width'],prior['unfamiliar'])
                    expected=[prior['scores']['INTERIOR'][0]-prior['scores']['INTERIOR'][3],prior['scores']['CELL'][0]-prior['scores']['CELL'][3]]
                    inherited_delta=max(inherited_delta,max(abs(word['scores'][i]-word['scores'][2]-expected[i]) for i in (0,1)))
                    assert inherited_delta<1e-8
                observed=old.base.moments(records,[r['text'] for r in records],fit['stock'],True);assert observed==row['observed']
                counted=indexed_counts([r['text'] for r in records],fit['stock']);assert counted==row['observed_pairs']
                generated={}
                for mode in study.MODES:
                    generated[mode]=[];assert len(row['generation'][mode])==19
                    for di,entry in enumerate(row['generation'][mode]):
                        gi=sorted(data['views'][view]['book']).index(group);mi=list(study.MODES).index(mode)
                        assert entry['seed']==2237000+100000*vi+10000*shape['folds'][group]+100*gi+1000000*mi+di
                        key='/'.join((view,group,mode,str(di)));path=out+'/generation/producer/'+key+'.json.gz'
                        assert entry['output']==dict(key=key,sha256=pr['outputs'][path])
                        texts=io.read_archive(path,pr['outputs'][path]);assert old.base.digest(texts)==entry['sha256']
                        assert len(texts)==len(records) and all([len(w) for w in t.split(' ')]==[len(w) for w in r['text'].split(' ')] for t,r in zip(texts,records))
                        moments=old.base.moments(records,texts,fit['stock'],True);counts=indexed_counts(texts,fit['stock'])
                        assert moments==entry['moments'] and counts==entry['pairs']
                        if di==0:
                            replay=study.draw(old.reused.schedule(records),fit,mode,entry['seed'],True,budget)
                            assert replay==texts;totals['selected_replays']+=1
                        generated[mode].append(dict(entry,moments=moments,pairs=counts));totals['cohorts']+=1;budget()
                book[group]=dict(row,words=words,observed=observed,observed_pairs=counted,generation=generated)
                totals['records']+=len(records);totals['words']+=len(words)
            assessment=study.assess(book,vi,True,budget);io.compare(assessment,data['views'][view]['assessment'],view+'/assessment',maximum)
            rebuilt[view]=dict(assessment=assessment)
        assert study.verdict(rebuilt)==data['outcome'] and totals==dict(fits=10,words=17676,records=2257,cohorts=3344,selected_replays=176)
        io.compare(inherited_delta,data['inherited_forecast_algebra_maximum_delta'],'inherited_forecast_algebra',maximum)
        budget();receipt=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            original_source_file_admissions=0,layout_metadata_reads=io.layout_paths(spec),maximum_delta=maximum,totals=dict(totals),
            independent_scalar_Counter_priors=True,all_new_generated_texts_recounted=True,
            shared_helpers='CONDITIONED_DRAW_FORWARD_LOG,COUNTER_ROWS,FORECAST_SCHEDULE,ASSESSMENT,INFERENCE',new_generation=True)
        io.write(out+'/independent_verification.json',receipt);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()))
        print(json.dumps(receipt),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
