"""Create new full-volume invented sources and genuine baseline reference texts."""
from pathlib import Path
from collections import Counter
from itertools import product
from random import Random
import argparse
import hashlib
import json
import os
import sys
import time

START=time.perf_counter()
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True)
    args=parser.parse_args();out=args.out;directory=(ROOT/out).resolve()
    assert directory.is_relative_to(ROOT/'results/preparation/20261121_internal_template/owned')
    directory.mkdir(parents=True,exist_ok=False)
    from tools.internal_template_runner import write,encode
    write(out+'/builder_started.json',dict(pid=os.getpid(),started_unix=time.time(),invented_only=True,
        native_source_file_admissions=0,hard_seconds=2400))
    def guard(event,arguments):
        if event!='open' or not arguments or not isinstance(arguments[0],(str,bytes,os.PathLike)):return
        p=Path(os.fsdecode(arguments[0])).resolve();mode=arguments[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(directory),'Owned builder write outside its new output'
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(ROOT):
            assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll'),'Owned builder attempted non-code source read'
    sys.addaudithook(guard)
    peak=0
    try:
        from tools import internal_template_study as study
        from src.statistics.factored_word_rows import FactoredPrior,compile_stock
        from src.statistics.shared_vocabulary_reuse import MutationIndex
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set())
            assert peak<768*1024**2 and time.perf_counter()-START<2400,'owned-builder resource bound'
        edges=(('q','y'),('o','y'),('s','r'),('d','l'),('k','n'),('t','m'))
        pools={width:[a+''.join(chars)+z for a,z in edges for chars in product('abcd',repeat=width-2)] for width in (5,6)}
        anchors={width:sorted(pool)[::max(1,len(pool)//12)][:12] for width,pool in pools.items()}
        by_fold={width:{f:[w for w in pool if w not in anchors[width] and
            int.from_bytes(hashlib.sha256(w.encode()).digest()[:4],'big')%5==f] for f in range(5)}
            for width,pool in pools.items()}
        groups=['OWN'+str(i).zfill(2) for i in range(45)]
        split={g:dict(split='train',pages=[g+'r',g+'v']) for g in groups}
        folds={g:i%5 for i,g in enumerate(groups)}
        views={};original=dict(role='FROZEN_TRAIN_MODEL_DEFINITION',
            protected_data_in_model_definitions=False,alphabet=list(study.base.ALPHABET),
            original_native_block_sha256='OWNED_INVENTED_NOT_NATIVE',
            owned_parameter_origin='SOURCE_FREE_INVENTED_FIXED_COEFFICIENTS',views={})
        returned={};frame_digests={};reference_manifest={}
        with (directory/'builder_progress.jsonl').open('xb') as progress:
            def checkpoint(value):
                progress.write(encode(value));progress.flush();budget()
            for vi,view in enumerate(study.VIEWS):
                rng=Random(2234003+100000*vi)
                count,words_total,group_count=(682,5000,43) if vi==0 else (1575,12676,45)
                sizes=[words_total//count+(i<words_total%count) for i in range(count)]
                deficit=sizes[-1]-1;sizes[-1]=1
                for i in range(deficit):sizes[i]+=1
                assert sum(sizes)==words_total
                records=[];serial=0
                for ri,size in enumerate(sizes):
                    group=groups[ri%group_count];fold=folds[group]
                    page=group+('r' if (ri//group_count)%2==0 else 'v')
                    selected=[]
                    for _ in range(size):
                        if ri==count-1:w='a'*512
                        elif serial%23==0:w=rng.choice('abcd')
                        elif serial%23==1:w=rng.choice(('ab','bc','cd','da'))
                        else:
                            width=5 if serial%3==0 else 6
                            w=rng.choice(anchors[width] if rng.random()<.1 else by_fold[width][fold])
                        selected.append(w);serial+=1
                    text=' '.join(selected)
                    assert 1<=len(text)<=512
                    records.append(dict(page=page,group=group,fold=fold,start=ri//group_count,
                        locus=page+'.P.'+str(ri//group_count+1),text=text,
                        source_word_indices=list(range(1,len(selected)+1)),
                        uncertainty={'owned_invented':True,'native_reading_claim':False}))
                records.sort(key=lambda r:(r['page'],r['start'],r['locus']))
                assert sum(len(r['text'].split(' ')) for r in records)==words_total
                frame_digests[view]=study.base.digest(records)
                original['views'][view]={};returned[view]={};fits={}
                for fold in range(5):
                    fitted=[r for r in records if r['fold'] not in (fold,(fold+1)%5)]
                    reserve=[r for r in records if r['fold']==(fold+1)%5]
                    held=[r for r in records if r['fold']==fold]
                    texts=[r['text']+' ' for r in fitted]
                    stock=frozenset(w for r in fitted for w in r['text'].split(' '))
                    prior=FactoredPrior(texts,study.base.ALPHABET)
                    original['views'][view][str(fold)]=dict(stock=sorted(stock),prior=prior.p.tolist(),
                        original_stock_sha256=study.base.digest(sorted(stock)),
                        original_model_input_sha256=study.base.digest(texts),
                        train_groups=sorted({r['group'] for r in fitted}),
                        reserve_groups=sorted({r['group'] for r in reserve}),
                        held_train_groups=sorted({r['group'] for r in held}),
                        vocabulary_offset=.4,substitution_weights=[.5,.25,.25])
                    returned[view][str(fold)]=dict(records_sha256=study.base.digest(reserve),
                        support={'passes':True,'owned_fixed_coefficients_not_native_estimates':True},
                        classes={'0':dict(offset=.7,status='FINITE_OFFSET'),
                                 '1':dict(offset=-.3,status='FINITE_OFFSET')})
                    fits[fold]=dict(prior=prior,stock=stock,compiled=compile_stock(stock,study.base.ALPHABET),
                        light_index=MutationIndex(stock,study.base.ALPHABET),vocabulary_offset=.4,
                        return_offsets=[.7,-.3],substitution_weights=[.5,.25,.25])
                    budget()
                book={}
                for gi,group in enumerate(sorted({r['group'] for r in records})):
                    selected=[r for r in records if r['group']==group];fit=fits[folds[group]]
                    forecasts=[];page=None
                    # Independent Counter histories supply the old observed-path
                    # common-body values checked by the subsequent actual study.
                    for r in selected:
                        if r['page']!=page:
                            rows,memory=study.new_history(fit,True);page=r['page']
                        rows.reset_context();words=r['text'].split(' ');ledger=[]
                        for wi,w in enumerate(words):
                            law=study.make_baseline(rows,memory,fit,len(w),True)
                            ledger.append(dict(position=wi,width=len(w),common_body_log=float(law.log_probability(w))))
                            rows.observe_word(w);memory.observe(w,wi+1<len(words));budget()
                        forecasts.append(dict(locus=r['locus'],words=ledger))
                    observed=study.base.moments(selected,[r['text'] for r in selected],fit['stock'],True)
                    cohorts=[]
                    for draw in range(19):
                        rng_gen=Random(2234090+100000*vi+1000*gi+draw)
                        page=None;generated=[]
                        for r in study.schedule(selected):
                            if r['page']!=page:
                                rows,memory=study.new_history(fit,False);page=r['page']
                            rows.reset_context();words=[]
                            for wi,width in enumerate(r['widths']):
                                w=study.make_baseline(rows,memory,fit,width,False).draw(rng_gen)
                                words.append(w);rows.observe_word(w);memory.observe(w,wi+1<len(r['widths']));budget()
                            generated.append(' '.join(words))
                        path=out+'/reference/'+view+'/'+group+'/'+str(draw)+'.json.gz'
                        write(path,generated,True)
                        # Hash written data from the encoded in-memory value;
                        # the builder never opens prior corpus/source archives.
                        import gzip
                        reference_manifest[path]=hashlib.sha256(gzip.compress(encode(generated),mtime=0)).hexdigest()
                        cohorts.append(dict(moments=study.base.moments(selected,generated,fit['stock'],True),
                            sha256=study.base.digest(generated),seed=2234090+100000*vi+1000*gi+draw,
                            owned_baseline_reference_simulation=True))
                        checkpoint(dict(stage='REFERENCE_COHORT_COMPLETE',view=view,group=group,draw=draw))
                    book[group]=dict(forecasts=forecasts,observed=observed,old_fixed_width_H_FRESH=cohorts)
                views[view]=dict(frames=records,book=book)
        archive=dict(source_role='DERIVED_TRAIN_COUNT_EXTENT_WIDTH_COMPARISON',protected_access=False,
            raw_frames_preserved=True,original_MS_first_words_omitted=True,supplied_counts_extents_layout=True,
            individual_widths_predicted=True,original_parameters_changed=False,new_fits=0,
            owned_invented_only=True,views=views)
        models=dict(original_models=original,return_fits=returned,new_fits=0,
                    original_parameters_changed=False,frame_digests=frame_digests)
        sources={}
        import gzip
        for name,value in (('archive',archive),('models',models)):
            path=out+'/'+name+'.json.gz';write(path,value,True)
            sources[path]=hashlib.sha256(gzip.compress(encode(value),mtime=0)).hexdigest()
        write(out+'/owned_layout.json',dict(split=split,folds=folds))
        budget()
        write(out+'/builder_complete.json',dict(status='COMPLETE',owned_invented_only=True,
            native_source_file_admissions=0,sources=sources,source_order=list(sources),
            reference_text_outputs=reference_manifest,records=2257,words=17676,
            view_groups=[43,45],baseline_cohorts=1672,source_first_words_omitted=True,
            seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            codepoint_volume_by_view={v:sum(len(r['text']) for r in value['frames']) for v,value in views.items()},
            fixture_source_coefficients_invented_not_native_fitted_values=True))
        print('OWNED_SOURCE_BUILDER_COMPLETE',out,flush=True)
    except BaseException as error:
        import traceback
        write(out+'/builder_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc(),native_source_file_admissions=0,
            seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise


if __name__=='__main__':main()
