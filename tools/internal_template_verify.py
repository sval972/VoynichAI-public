"""Output-only reconstruction with positive cell masses and deletion-bucket counts."""
import argparse
from collections import Counter
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import time

START=time.perf_counter()
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import internal_template_runner as io


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--spec',required=True)
    args=parser.parse_args();spec=io.load(args.spec)
    sources,out,directory,_=io.validate_sources(spec,spec['owned'])
    producer=io.load(out+'/producer_complete.json');auditor=io.load(out+'/auditor_complete.json')
    assert producer['status']=='COMPLETE' and auditor['status']=='AUDIT_PASS'
    assert producer['freeze_commit']==auditor['freeze_commit']
    freeze=producer['freeze_commit']
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    hashing=set();metadata={io.resolved(args.spec)}
    if spec['owned']:
        metadata.update((io.resolved(spec['layout']),io.resolved(spec['owned_reference_manifest'])))
        reference_root=io.resolved(spec['owned_root']+'/reference')
    else:
        metadata.update((ROOT/'data/metadata/folio_split.json',ROOT/'data/metadata/E005_development_folds.json'))
        reference_root=None
    def guard(event,arguments):
        if event!='open' or not arguments or not isinstance(arguments[0],(str,bytes,os.PathLike)):return
        p=Path(os.fsdecode(arguments[0])).resolve();mode=arguments[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(directory),'Verifier write outside registered output'
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(ROOT):
            assert (p.suffix.lower() in ('.py','.pyc','.pyd','.dll') or p in metadata or p in hashing or
                p.is_relative_to(directory) or (reference_root is not None and p.is_relative_to(reference_root))), 'Verifier attempted old source body read'
    sys.addaudithook(guard)
    for path,expected in spec['bindings'].items():
        hashing.add(io.resolved(path))
        try:assert io.digest(path)==expected,path
        finally:hashing.remove(io.resolved(path))
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),started_unix=time.time(),
        original_source_file_admissions=0,owned=spec['owned'],freeze_commit=freeze))
    peak=0
    try:
        from tools import internal_template_study as study
        from src.statistics import template_identity as identity
        from src.statistics.hurdle_edge_cells import hurdle_cell_log_mass
        from src.statistics.factored_word_rows import FactoredPrior,compile_stock
        from src.statistics.shared_vocabulary_reuse import MutationIndex
        from tools.internal_template_pure_helpers import indexed_counts
        from tools.prepare_unit_edit_reference import working_set
        # Fresh process only: replace the guarded fast path by the original
        # always-positive oracle for every reconstructed probability query.
        identity.fast_hurdle_cell_log_mass=lambda law,word,audit=False,counters=None:hurdle_cell_log_mass(law,word)
        def budget():
            nonlocal peak
            peak=max(peak,working_set())
            assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for receipt in (producer,auditor):
            for path,expected in receipt['outputs'].items():assert io.digest(path)==expected,path
        data=io.read_archive(out+'/producer.json.gz',producer['outputs'][out+'/producer.json.gz'])
        models=io.read_archive(out+'/producer_models.json.gz',producer['outputs'][out+'/producer_models.json.gz'])
        assert data['outcome']==producer['outcome']==auditor['outcome']
        assert models['original_parameters_changed'] is False
        layout=io.load(spec['layout']) if spec['owned'] else dict(split=io.load('data/metadata/folio_split.json'),
            folds=io.load('data/metadata/E005_development_folds.json')['folds'])
        if spec['owned'] and data['outcome'].startswith('UNASSESSABLE'):
            raise RuntimeError('Full owned qualification requires a fully exercised supported study')
        reserve_gate=data['outcome']=='UNASSESSABLE_INTERNAL_TEMPLATE_RESERVE'
        opportunity_gate=data['outcome']=='UNASSESSABLE_INTERNAL_TEMPLATE_OPPORTUNITIES'
        assert models['new_alpha_scalars']==(0 if reserve_gate else 10)
        if reserve_gate:
            assert data['views']=={} and models['template_fits']=={}
            support={}
            for vi,view in enumerate(study.VIEWS):
                frames=data['gate_frames'][view]
                assert len(frames)==(682,1575)[vi]
                assert sum(len(r['text'].split(' ')) for r in frames)==(5000,12676)[vi]
                assert study.base.digest(frames)==models['frame_digests'][view]
                support[view]={}
                for r in frames:
                    assert layout['split'][r['group']]['split']=='train'
                    assert r['page'] in layout['split'][r['group']]['pages']
                    assert r['fold']==layout['folds'][r['group']]
                for fold in range(5):
                    selected=[r for r in frames if r['fold']==(fold+1)%5]
                    panel=dict(groups=len({r['group'] for r in selected}),
                        words=sum(len(r['text'].split(' ')) for r in selected))
                    panel['passes']=panel['groups']>=6 and panel['words']>=200
                    support[view][str(fold)]=panel
            assert support==data['support']==models['reserve_support']
            assert not all(p['passes'] for v in support.values() for p in v.values())
            io.write(out+'/independent_verification.json',dict(status='PASS_UNASSESSABLE',
                outcome=data['outcome'],method='NEW_OUTPUT_ROLE_AND_RESERVE_CENSUS',
                original_source_file_admissions=0,full_qualification=False))
            io.write(out+'/verification_finished.json',dict(status='PASS_UNASSESSABLE',pid=os.getpid(),original_source_file_admissions=0))
            print('PASS_UNASSESSABLE_RESERVE',flush=True);return
        original=models['original_models'];maximum=[0.,'start'];totals=Counter();rebuilt={}
        construction=identity.ConstructionBudget(budget)
        owned_reference=io.load(spec['owned_reference_manifest']) if spec['owned'] else None
        for vi,view in enumerate(study.VIEWS):
            frames=data['gate_frames'][view] if opportunity_gate else data['views'][view]['frames']
            fits={}
            assert models['frame_digests'][view]==study.base.digest(frames)
            for r in frames:
                assert layout['split'][r['group']]['split']=='train'
                assert r['page'] in layout['split'][r['group']]['pages'] and r['fold']==layout['folds'][r['group']]
            for fold in range(5):
                fitting=[r for r in frames if r['fold'] not in (fold,(fold+1)%5)]
                reserve=[r for r in frames if r['fold']==(fold+1)%5]
                counts=Counter(w for r in fitting for w in r['text'].split(' '));stock=frozenset(counts)
                definition=original['views'][view][str(fold)]
                assert stock==frozenset(definition['stock'])
                assert study.base.digest([r['text']+' ' for r in fitting])==definition['original_model_input_sha256']
                prior=FactoredPrior([r['text']+' ' for r in fitting],study.base.ALPHABET,True)
                assert __import__('numpy').max(abs(prior.p-__import__('numpy').array(definition['prior'])))<1e-12
                index=identity.TemplateIndex(counts,True,construction)
                saved=models['template_fits'][view][str(fold)]
                io.compare(saved['template_index'],index.definition(),view+'/index/'+str(fold),maximum)
                offsets=models['return_fits'][view][str(fold)]
                assert offsets['records_sha256']==study.base.digest(reserve)
                fit=dict(prior=prior,stock=stock,compiled=compile_stock(stock,study.base.ALPHABET),
                    light_index=MutationIndex(stock,study.base.ALPHABET,True),templates=index,
                    vocabulary_offset=definition['vocabulary_offset'],substitution_weights=definition['substitution_weights'],
                    return_offsets=[offsets['classes'][str(u)]['offset'] for u in (0,1)])
                alpha=study.reserve_alpha(reserve,fit,True,budget)
                io.compare(saved['alpha_fit'],alpha,view+'/alpha/'+str(fold),maximum)
                fit['alpha_fit']=alpha;fits[fold]=fit;totals['fits']+=1
            variable,unknown=Counter(),Counter();page=None
            for r in frames:
                fit=fits[r['fold']]
                if r['page']!=page:
                    rows,memory=study.new_history(fit,True);page=r['page']
                rows.reset_context();selected=r['text'].split(' ')
                for wi,w in enumerate(selected):
                    baseline=study.make_baseline(rows,memory,fit,len(w),True)
                    variable[r['group']]+=int(identity.variable_opportunity(baseline,fit['templates'],w,True))
                    unknown[r['group']]+=int(w not in fit['stock'])
                    rows.observe_word(w);memory.observe(w,wi+1<len(selected));budget()
            support=dict(variable_positions=sum(variable.values()),variable_groups=sum(n>0 for n in variable.values()),
                unfamiliar_words=sum(unknown.values()),unfamiliar_groups=sum(n>0 for n in unknown.values()),
                variable_by_group=dict(variable),unfamiliar_by_group=dict(unknown))
            support['passes']=min(support['variable_groups'],support['unfamiliar_groups'])>=20 and min(support['variable_positions'],support['unfamiliar_words'])>=150
            assert support==(data['support'][view] if opportunity_gate else data['views'][view]['support'])
            if opportunity_gate:
                rebuilt[view]=support;totals['records']+=len(frames)
                continue
            book={}
            for gi,(group,old) in enumerate(sorted(data['views'][view]['book'].items())):
                records=[r for r in frames if r['group']==group];fit=fits[layout['folds'][group]]
                words=study.forecast(records,fit,True,budget)
                io.compare(old['words'],words,view+'/'+group+'/words',maximum)
                observed=study.base.moments(records,[r['text'] for r in records],fit['stock'],True)
                assert observed==old['observed']
                actual=indexed_counts([r['text'] for r in records],fit['stock'])
                assert actual==old['observed_pairs']
                new=dict(old,words=words,observed_pairs=actual,generation={'BASE':old['generation']['BASE']})
                for mi,mode in enumerate(study.MODELS[:3]):
                    new['generation'][mode]=[]
                    for draw,cohort in enumerate(old['generation'][mode]):
                        expected_seed=2234000+100000*vi+10000*layout['folds'][group]+100*gi+1000000*mi+draw
                        assert cohort['seed']==expected_seed
                        path=out+'/generation/producer/'+cohort['output']['key']+'.json.gz'
                        assert producer['outputs'][path]==cohort['output']['sha256']
                        texts=io.read_archive(path,cohort['output']['sha256'])
                        assert study.base.digest(texts)==cohort['sha256']
                        assert [[len(w) for w in t.split(' ')] for t in texts]==[r['widths'] for r in study.schedule(records)]
                        moments=study.base.moments(records,texts,fit['stock'],True)
                        counted=indexed_counts(texts,fit['stock'])
                        assert moments==cohort['moments'] and counted==cohort['pairs']
                        if draw==0:
                            assert study.draw(study.schedule(records),fit,mode,cohort['seed'],True,budget)==texts
                            totals['selected_exact_generation_replays']+=1
                        new['generation'][mode].append(dict(cohort,moments=moments,pairs=counted))
                        totals['new_cohorts']+=1;budget()
                if owned_reference is not None:
                    for draw,cohort in enumerate(old['generation']['BASE']):
                        path=spec['owned_root']+'/reference/'+view+'/'+group+'/'+str(draw)+'.json.gz'
                        texts=io.read_archive(path,owned_reference['reference_text_outputs'][path])
                        assert study.base.digest(texts)==cohort['sha256']
                        assert study.base.moments(records,texts,fit['stock'],True)==cohort['moments']
                        totals['owned_reference_text_checks']+=1
                book[group]=new;totals['records']+=len(records);totals['forecast_words']+=len(words)
            assessment=study.assess(book,vi,True,budget)
            io.compare(data['views'][view]['assessment'],assessment,view+'/assessment',maximum)
            rebuilt[view]=dict(data['views'][view],book=book,assessment=assessment)
        if opportunity_gate:
            assert not all(p['passes'] for p in rebuilt.values())
            assert totals['fits']==10 and totals['records']==2257 and totals['new_cohorts']==0
            io.write(out+'/independent_verification.json',dict(status='PASS_UNASSESSABLE',
                outcome=data['outcome'],method='NEW_OUTPUT_TEMPLATE_AND_OPPORTUNITY_RECONSTRUCTION',
                **dict(totals),maximum_delta=maximum,original_source_file_admissions=0,full_qualification=False))
            io.write(out+'/verification_finished.json',dict(status='PASS_UNASSESSABLE',pid=os.getpid(),original_source_file_admissions=0))
            print('PASS_UNASSESSABLE_OPPORTUNITIES',flush=True);return
        assert study.verdict(rebuilt)==data['outcome']
        assert (totals['fits'],totals['records'],totals['forecast_words'],totals['new_cohorts'])==(10,2257,17676,5016)
        proof=dict(status='PASS',**dict(totals),maximum_delta=maximum,
            method='POSITIVE_BOUNDARY_TRIE_EXIT; COUNTER_ROWS; PAIRWISE_FAMILY_DISCOVERY; DIRECT_EXPERT_LOGS; DELETION_BUCKET_COUNTS',
            reused='qualified H_FRESH law, template estimator interface, MAP objective, posterior identities and group inference',
            inherited_native_reference_texts_not_reopened=True,original_source_file_admissions=0,
            seconds=time.perf_counter()-START,peak_working_set_bytes=peak)
        io.write(out+'/independent_verification.json',proof)
        io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid(),original_source_file_admissions=0))
        print(proof,flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),original_source_file_admissions=0))
        raise


if __name__=='__main__':main()
