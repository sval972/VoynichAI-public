"""Prospective descriptive censuses from the current study's NEW outputs only."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import os
import sys
import time

PROCESS_STARTED=time.perf_counter()
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def census(records,fits,audit,budget=lambda:None):
    from tools import internal_template_study as study
    from src.statistics.template_identity import variable_opportunity
    by_group={};page=None
    for record in records:
        fit=fits[record['fold']]
        if record['page']!=page:
            rows,memory=study.new_history(fit,audit);page=record['page']
        rows.reset_context();words=record['text'].split(' ')
        counts=by_group.setdefault(record['group'],Counter())
        for i,word in enumerate(words):
            baseline=study.make_baseline(rows,memory,fit,len(word),audit)
            unknown=int(word not in fit['stock'])
            variable=int(variable_opportunity(baseline,fit['templates'],word,audit))
            available=int(any(fit['templates'].cell_totals(word,baseline.parts(unknown)[0],audit)))
            hit=int(bool(fit['templates'].by_word.get(word)))
            for key,value in dict(words=1,unfamiliar_words=unknown,
                    variable_opportunities=variable,unfamiliar_variable_opportunities=unknown*variable,
                    available_family_cells=available,unfamiliar_available_family_cells=unknown*available,
                    target_family_hits=hit,unfamiliar_target_family_hits=unknown*hit).items():
                counts[key]+=value
            rows.observe_word(word);memory.observe(word,i+1<len(words));budget()
    totals=Counter()
    for counts in by_group.values():totals.update(counts)
    return dict(totals=dict(totals),by_group={g:dict(n) for g,n in sorted(by_group.items())},
        groups_with_unfamiliar_variable_opportunities=sum(n['unfamiliar_variable_opportunities']>0 for n in by_group.values()),
        groups_with_unfamiliar_target_family_hits=sum(n['unfamiliar_target_family_hits']>0 for n in by_group.values()),
        descriptive_only=True,additional_gate=False)


def main():
    from tools import internal_template_runner as io
    parser=argparse.ArgumentParser();parser.add_argument('--spec',required=True)
    args=parser.parse_args();spec=io.load(args.spec)
    _,out,directory,_=io.validate_sources(spec,spec['owned'])
    producer=io.load(out+'/producer_complete.json')
    assert producer['status']=='COMPLETE' and producer['owned'] is spec['owned']
    assert producer['sources_consumed']==spec['source_order']
    auditor=io.load(out+'/auditor_complete.json')
    verification=io.load(out+'/independent_verification.json')
    assert auditor['status']=='AUDIT_PASS' and verification['status'] in ('PASS','PASS_UNASSESSABLE')
    assert auditor['freeze_commit']==producer['freeze_commit']
    source_paths={out+'/producer.json.gz',out+'/producer_models.json.gz'}
    assert all(p in producer['outputs'] for p in source_paths)
    def guard(event,arguments):
        if event!='open' or not arguments or not isinstance(arguments[0],(str,bytes,os.PathLike)):return
        p=Path(os.fsdecode(arguments[0])).resolve();mode=arguments[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert p.is_relative_to(directory),'Diagnostic write outside new outputs'
            if '+' not in mode and 'r' not in mode:return
        if p.is_relative_to(ROOT):
            assert p.suffix.lower() in ('.py','.pyc','.pyd','.dll') or p.is_relative_to(directory),'Diagnostic attempted original-source read'
    sys.addaudithook(guard)
    started=PROCESS_STARTED;peak=0
    from tools import internal_template_study as study
    from src.statistics.template_identity import TemplateIndex,ConstructionBudget
    from src.statistics.factored_word_rows import FactoredPrior,compile_stock
    from src.statistics.shared_vocabulary_reuse import MutationIndex
    from tools.prepare_unit_edit_reference import working_set
    def budget():
        nonlocal peak
        peak=max(peak,working_set())
        assert peak<768*1024**2 and time.perf_counter()-started<12000
    data=io.read_archive(out+'/producer.json.gz',producer['outputs'][out+'/producer.json.gz'])
    assert data['source_role']=='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY' and data['protected_access'] is False
    if data['outcome'].startswith('UNASSESSABLE'):
        io.write(out+'/opportunity_diagnostics.json',dict(status='SKIPPED_UNASSESSABLE',outcome=data['outcome'],original_source_file_admissions=0));return
    assert verification['status']=='PASS'
    models=io.read_archive(out+'/producer_models.json.gz',producer['outputs'][out+'/producer_models.json.gz'])
    answers=[]
    for audit in (False,True):
        construction=ConstructionBudget(budget);views={}
        for view in study.VIEWS:
            records=data['views'][view]['frames'];fits={}
            for fold in range(5):
                fitting=[r for r in records if r['fold'] not in (fold,(fold+1)%5)]
                counts=Counter(w for r in fitting for w in r['text'].split(' '))
                definition=models['original_models']['views'][view][str(fold)]
                assert sorted(counts)==definition['stock']
                prior=FactoredPrior([r['text']+' ' for r in fitting],study.base.ALPHABET,audit)
                assert __import__('numpy').max(abs(prior.p-__import__('numpy').array(definition['prior'])))<1e-12
                index=TemplateIndex(counts,audit,construction)
                io.compare(index.definition(),models['template_fits'][view][str(fold)]['template_index'])
                fits[fold]=dict(prior=prior,stock=frozenset(counts),compiled=compile_stock(counts,study.base.ALPHABET),
                    light_index=MutationIndex(counts,study.base.ALPHABET,audit),templates=index,
                    vocabulary_offset=definition['vocabulary_offset'],substitution_weights=definition['substitution_weights'],
                    return_offsets=[models['return_fits'][view][str(fold)]['classes'][str(u)]['offset'] for u in (0,1)])
            views[view]=census(records,fits,audit,budget)
            expected=data['views'][view]['support']
            assert views[view]['totals']['variable_opportunities']==expected['variable_positions']
            assert views[view]['totals']['unfamiliar_words']==expected['unfamiliar_words']
        answers.append(views)
    assert answers[0]==answers[1]
    result=dict(status='PASS',views=answers[0],descriptive_only=True,original_source_file_admissions=0,
        original_parameters_changed=False,new_fits=0,code='tools/template_opportunity_diagnostics.py',
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        base_freeze_commit=producer['freeze_commit'],
        seconds=time.perf_counter()-started,peak_working_set_bytes=peak,
        reused_variable_opportunity_definition=True,independent_rows_and_template_discovery=True)
    io.write(out+'/opportunity_diagnostics.json',result)
    print('OUTPUT_ONLY_OPPORTUNITY_DIAGNOSTICS_PASS',flush=True)


if __name__=='__main__':main()
