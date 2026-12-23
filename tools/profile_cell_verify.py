"""Rebuild every new output score and cell with no original archive admission."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
START=time.perf_counter();ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools import profile_cell_runner as io


def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);args=p.parse_args();spec=io.load(args.spec)
    _,_,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit']
    freeze=pr['freeze_commit'];assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+args.spec],cwd=ROOT)).hexdigest()==io.digest(args.spec)
    admitted=set();hashing=set();io.install_guard(args.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_file_admissions=0))
    peak=0
    try:
        from tools import profile_cell_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            layout=[]
            for path in io.layout_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush()
                admitted.add(io.resolved(path))
                try:layout.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=layout[0] if spec['owned'] else dict(split=layout[0],folds=layout[1]['folds'])
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz'])
        models=io.read_archive(out+'/producer_models.json.gz',pr['outputs'][out+'/producer_models.json.gz'])
        rebuilt=study.evaluate(study.parent_from_output(data),models,shape['split'],shape['folds'],True,spec['owned'],budget,lambda r:None)
        maximum=io.compare(data,rebuilt)
        words=sum(len(r['words']) for x in data['views'].values() for r in x['book'].values())
        records=sum(len(x['frames']) for x in data['views'].values());assert words==17676 and records==2257
        assert study.verdict(rebuilt['views'])==data['outcome']
        budget();receipt=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,
            original_source_file_admissions=0,layout_metadata_reads=io.layout_paths(spec),maximum_delta=maximum,
            words=words,records=records,fits=10,shared_helpers='CELL_MASS_FORWARD_LOG,COUNTER_ROWS,FORECAST_SCHEDULE,ASSESSMENT,INFERENCE',
            independent_scalar_Counter_priors=True,all_word_cells_and_full_scores_reconstructed=True,new_generation=False)
        io.write(out+'/independent_verification.json',receipt);io.write(out+'/verification_finished.json',dict(pid=os.getpid(),status='PASS'))
        print(json.dumps(receipt),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),seconds=time.perf_counter()-START,peak_working_set_bytes=peak))
        raise
if __name__=='__main__':main()
