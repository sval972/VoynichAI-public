"""Output-only exact-binary-rational accounting; original probabilities inherited."""
import argparse,hashlib,json,os,subprocess,sys,time
from collections import Counter
from fractions import Fraction
from math import comb,fsum
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import profile_policy_runner as io

def reconstruct(row,frames):
    eps=Fraction.from_float(1e-8);ledger=[];counts={};locus=None;seen=[];observed=0;upper=Fraction(0);raws=Fraction(0);old=Fraction(0);same=0;j=0
    sizes={r['locus']:len(r['source_word_indices']) for r in frames}
    for w in row['words']:
        if w['locus']!=locus:locus=w['locus'];counts={};j=0;seen.append(locus)
        assert w['position']==j and j<sizes[locus];q=counts.get(w['width'],0)
        assert q==w['donors'] and isinstance(w['observed'],int) and 0<=w['observed']<=q
        values=[Fraction.from_float(x) for x in w['components']];raw=max(values);guard=min(Fraction(q),raw+eps*q)
        assert all(0<=x<=q+eps*max(q,1) for x in values)
        if q==0:assert all(x==0 for x in values)
        ledger.append(dict(w,raw_upper=float(raw),guarded_upper=float(guard)))
        observed+=w['observed'];upper+=guard;raws+=raw;old+=Fraction.from_float(w['original_WORD_RESET_expectation']);same+=q
        counts[w['width']]=q+1;j+=1
    assert seen==list(sizes) and len(ledger)==sum(sizes.values())
    den=sum(comb(n,2) for n in sizes.values());assert den==row['all_pairs'] and den>0
    assert observed==row['observed_near_pairs'] and same==row['same_width_pairs']
    return dict(row,words=ledger,records=len(frames),observed_rate=float(Fraction(observed,den)),raw_upper_rate=float(raws/den),
        guarded_upper_rate=float(upper/den),gap=float((observed-upper)/den),original_WORD_RESET_gap=float((observed-old)/den),
        envelope_uplift=float((upper-old)/den),numerical_guard_rate=float((upper-raws)/den))

def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);args=p.parse_args();spec=io.load(args.spec)
    _,_,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    admitted=set();hashing=set();io.install_guard(args.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0));peak=0
    try:
        from tools import profile_policy_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==1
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
        assert data['source_role']=='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY' and data['forecasts_inherited_from_qualified_source']
        assert data['probability_certificate'] is False and data['numerical_accuracy_assumption_per_donor']==study.EPS
        assert data['all_histories_actual_observed_prefix'] and data['actual_target_characters_used_in_expectation'] is False
        proxy=dict(data,source_role='DERIVED_TRAIN_OBSERVED_PREFIX_NEAR',original_parameters_changed=False)
        study.shape_check(proxy,shape['split'],shape['folds'],spec['owned'])
        maximum=[0.,'start'];totals=Counter();rebuilt={}
        for vi,v in enumerate(study.VIEWS):
            book={};frames=data['views'][v]['frames']
            for g,row in data['views'][v]['book'].items():
                selected=[r for r in frames if r['group']==g];rebuiltrow=reconstruct(row,selected)
                io.compare(rebuiltrow,row,v+'/'+g,maximum);book[g]=rebuiltrow;totals['words']+=len(row['words']);totals['records']+=len(selected);budget()
            assessment=study.assess(book,vi,True);io.compare(assessment,data['views'][v]['assessment'],v+'/assessment',maximum)
            rebuilt[v]=dict(assessment=assessment)
        assert totals==dict(words=17676,records=2257) and study.verdict(rebuilt)==data['outcome'];budget()
        receipt=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            original_source_file_admissions=0,layout_metadata_reads=io.layout_paths(spec),maximum_delta=maximum,totals=dict(totals),
            independent_exact_binary_rational_accounting=True,original_probability_kernels_recertified=False,
            original_spelling_predicates_reclassified=False,inherited_component_values_and_observed_event_annotations=True,
            shared_helpers='ROLE_SHAPE_GUARDS,GROUP_INFERENCE',new_generation=False)
        io.write(out+'/independent_verification.json',receipt);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()))
        print(json.dumps(receipt),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
