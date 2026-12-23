"""New-output-only prior, forecast, cohort and decision reconstruction."""
import argparse
from collections import Counter
import hashlib,os,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import productive_profile_runner as io


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--spec',required=True);args=parser.parse_args()
    spec=io.load(args.spec);sources,out,directory,_=io.validate_sources(spec,spec['owned'])
    p=io.load(out+'/producer_complete.json');a=io.load(out+'/auditor_complete.json')
    assert p['status']=='COMPLETE' and a['status']=='AUDIT_PASS' and p['freeze_commit']==a['freeze_commit']
    freeze=p['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    hashing=set();metadata={io.resolved(args.spec),io.resolved(spec['class_definition'])}
    if spec['owned']:metadata.add(io.resolved(spec['layout']))
    else:metadata.update((ROOT/'data/metadata/folio_split.json',ROOT/'data/metadata/E005_development_folds.json'))
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        path=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert path.is_relative_to(directory)
            if '+' not in mode and 'r' not in mode:return
        if path.is_relative_to(ROOT):
            assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll') or path in metadata or path in hashing or path.is_relative_to(directory),'Verifier unregistered body: '+str(path)
    sys.addaudithook(guard)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0))
    peak=0
    try:
        from tools import productive_profile_study as study
        from tools.productive_profile_oracle import prior as oracle_prior
        from tools.internal_template_pure_helpers import indexed_counts
        from tools.prepare_unit_edit_reference import working_set
        from src.statistics.factored_word_rows import compile_stock
        from src.statistics.shared_vocabulary_reuse import MutationIndex
        import numpy as np
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,sha in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==sha,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (p,a):
            for path,sha in receipt['outputs'].items():assert io.digest(path)==sha,path
        data=io.read_archive(out+'/producer.json.gz',p['outputs'][out+'/producer.json.gz'])
        models=io.read_archive(out+'/producer_models.json.gz',p['outputs'][out+'/producer_models.json.gz'])
        assert data['outcome']==p['outcome']==a['outcome'] and models['original_parameters_changed'] is False
        classes=io.load(spec['class_definition'])
        layout=io.load(spec['layout']) if spec['owned'] else dict(split=io.load('data/metadata/folio_split.json'),folds=io.load('data/metadata/E005_development_folds.json')['folds'])
        original=models['original_models'];maximum=[0.,'start'];totals=Counter();rebuilt={};support={}
        for vi,v in enumerate(study.VIEWS):
            frames=data.get('gate_frames',{}).get(v) if data['outcome'].startswith('UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES') else data['views'][v]['frames']
            assert len(frames)==(682,1575)[vi] and study.base.digest(frames)==models['frame_digests'][v]
            assert all(layout['split'][r['group']]['split']=='train' and r['page'] in layout['split'][r['group']]['pages'] and r['fold']==layout['folds'][r['group']] for r in frames)
            fits={};support[v]={};cg=classes['views'][v]['class_groups']
            for fold in range(5):
                fitting=[r for r in frames if r['fold'] not in (fold,(fold+1)%5)]
                reserve=[r for r in frames if r['fold']==(fold+1)%5];texts=[r['text']+' ' for r in fitting]
                stock=frozenset(w for r in fitting for w in r['text'].split(' '));d=original['views'][v][str(fold)]
                assert stock==frozenset(d['stock']) and study.base.digest(texts)==d['original_model_input_sha256']
                assert study.base.digest(sorted(stock))==d['original_stock_sha256']
                common=oracle_prior(texts,texts,study.base.ALPHABET)
                io.compare(common.p.tolist(),d['prior'],v+'/pooled_prior/'+str(fold),maximum)
                support[v][str(fold)]={};selected={}
                for z in ('A','B'):
                    members=[r for r in fitting if r['group'] in cg[z]];selected[z]=[r['text']+' ' for r in members]
                    s=dict(groups=len({r['group'] for r in members}),folds=len({r['fold'] for r in members}),words=sum(len(r['text'].split(' ')) for r in members))
                    s['passes']=s['groups']>=5 and s['folds']==3 and s['words']>=100;support[v][str(fold)][z]=s
                if data['outcome'].startswith('UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES'):continue
                if not all(s['passes'] for s in support[v][str(fold)].values()):continue
                from fractions import Fraction
                n=[support[v][str(fold)][z]['groups'] for z in ('A','B')];prob=Fraction(n[0]+1,sum(n)+2)
                profiles=[oracle_prior(texts,selected[z],study.base.ALPHABET) for z in ('A','B')]
                definition=dict(mixture_prior_exact=str(prob),fitting_class_groups={z:sorted({r['group'] for r in fitting if r['group'] in cg[z]}) for z in ('A','B')},
                    class_input_digests={z:study.base.digest(sorted(selected[z])) for z in ('A','B')},profiles=[x.p.tolist() for x in profiles],
                    pooled_lower_order_shared=True,target_labels_used=False,original_coefficients_unchanged=True)
                io.compare(definition,models['profile_fits'][v][str(fold)],v+'/profile/'+str(fold),maximum)
                returned=models['return_fits'][v][str(fold)];assert returned['records_sha256']==study.base.digest(reserve)
                fits[fold]=dict(prior=common,profiles=profiles,mixture_prior=[float(prob),float(1-prob)],stock=stock,
                    compiled=compile_stock(stock,study.base.ALPHABET),light_index=MutationIndex(stock,study.base.ALPHABET,True),
                    vocabulary_offset=d['vocabulary_offset'],substitution_weights=d['substitution_weights'],
                    return_offsets=[returned['classes'][str(u)]['offset'] for u in (0,1)])
                totals['fits']+=1;budget()
            io.compare(support[v],models['class_support'][v],v+'/support',maximum)
            if data['outcome'].startswith('UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES'):continue
            rebuilt_book={}
            for g,book in data['views'][v]['book'].items():
                records=[r for r in frames if r['group']==g];fit=fits[layout['folds'][g]]
                ledger=study.forecast(records,fit,True,budget)
                io.compare(ledger,book['words'],v+'/'+g+'/forecast',maximum)
                observed=study.base.moments(records,[r['text'] for r in records],fit['stock'],True)
                assert observed==book['observed']
                counted=indexed_counts([r['text'] for r in records],fit['stock']);assert counted==book['observed_pairs']
                generations={'BASE':book['generation']['BASE']}
                assert len(generations['BASE'])==19
                for mode in study.MODELS[:3]:
                    generations[mode]=[]
                    for di,row in enumerate(book['generation'][mode]):
                        key='/'.join((v,g,mode,str(di)));path=out+'/generation/producer/'+key+'.json.gz'
                        assert row['output']['key']==key and row['output']['sha256']==p['outputs'][path]
                        texts=io.read_archive(path,p['outputs'][path]);assert study.base.digest(texts)==row['sha256']
                        assert len(texts)==len(records)
                        assert all([len(w) for w in text.split(' ')]==[len(w) for w in r['text'].split(' ')] for text,r in zip(texts,records))
                        moments=study.base.moments(records,texts,fit['stock'],True);counts=indexed_counts(texts,fit['stock'])
                        assert moments==row['moments'] and counts==row['pairs']
                        if di==0:
                            replay=study.draw(study.reused.schedule(records),fit,mode,row['seed'],True,budget)
                            assert replay==texts;totals['selected_replays']+=1
                        generations[mode].append(dict(row,moments=moments,pairs=counts));totals['cohorts']+=1;budget()
                rebuilt_book[g]=dict(book,words=ledger,observed=observed,observed_pairs=counted,generation=generations)
                totals['words']+=len(ledger);totals['records']+=len(records)
            assessment=study.assess(rebuilt_book,vi,True,budget)
            io.compare(assessment,data['views'][v]['assessment'],v+'/assessment',maximum)
            rebuilt[v]=dict(support_passes=True,assessment=assessment)
        if data['outcome'].startswith('UNASSESSABLE_PRODUCTIVE_PROFILE_CLASSES'):
            assert not all(s['passes'] for x in support.values() for y in x.values() for s in y.values())
            assert data['views']=={} and models['profile_fits']=={} and models['new_profile_priors']==0
        else:
            assert models['new_profile_priors']==20 and study.verdict(rebuilt)==data['outcome']
            assert totals['words']==17676 and totals['records']==2257 and totals['cohorts']==5016
        budget();receipt=dict(status='PASS',outcome=data['outcome'],original_source_file_admissions=0,
            independent_scalar_Counter_priors=True,all_new_generated_texts_recounted=True,
            inherited_BASE_texts_reopened=False,shared_helpers='HURDLE_KERNEL,ROW_COUNTER,FORECAST_SCHEDULE,DRAW,ASSESSMENT,INFERENCE',
            totals=dict(totals),maximum_delta=maximum,seconds=time.perf_counter()-START,peak_working_set_bytes=peak)
        io.write(out+'/independent_verification.json',receipt)
        io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid(),original_source_file_admissions=0))
        print(__import__('json').dumps(receipt),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise


if __name__=='__main__':main()
