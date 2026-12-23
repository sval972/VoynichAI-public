"""Recount all saved words using NEW emitted counts/GEN/definitions only."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));START=time.perf_counter()
from tools import palette_near_runner as io
def main():
    p=argparse.ArgumentParser();p.add_argument('--spec',required=True);a=p.parse_args();spec=io.load(a.spec)
    sources,order,out,directory=io.validate(spec,spec['owned']);pr=io.load(out+'/producer_complete.json');ar=io.load(out+'/auditor_complete.json')
    assert pr['status']=='COMPLETE' and ar['status']=='AUDIT_PASS' and pr['freeze_commit']==ar['freeze_commit'];freeze=pr['freeze_commit']
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    assert hashlib.sha256(subprocess.check_output(['git','show',freeze+':'+a.spec],cwd=ROOT)).hexdigest()==io.digest(a.spec)
    admitted=set();hashing=set();io.install_guard(a.spec,directory,admitted,hashing)
    io.write(out+'/verification_started.json',dict(pid=os.getpid(),freeze_commit=freeze,original_source_admissions=0))
    peak=0
    try:
        from tools import palette_near_study as study
        from tools.prepare_unit_edit_reference import working_set
        def budget():
            nonlocal peak
            peak=max(peak,working_set());assert peak<io.MEMORY_BYTES and time.perf_counter()-START<io.HARD_SECONDS
        for path,h in spec['bindings'].items():
            hashing.add(io.resolved(path))
            try:assert io.digest(path)==h,path
            finally:hashing.remove(io.resolved(path))
        for receipt in (pr,ar):
            assert len(receipt['outputs'])==3 and receipt['protected_source_admissions']==receipt['new_generations']==receipt['new_model_fits']==0
            assert receipt['source_GEN_and_definition_bytes_preserved'] and receipt['typed_counts_reproduced']
            for path,h in receipt['outputs'].items():assert io.digest(path)==h,path
        assert pr['outputs'][out+'/producer_generations.jsonl.gz']==ar['outputs'][out+'/auditor_generations.jsonl.gz']==sources[order[1]]
        assert pr['outputs'][out+'/producer_definitions.json']==ar['outputs'][out+'/auditor_definitions.json']==sources[order[2]]
        values=[]
        with io.resolved(out+'/verification_metadata_journal.jsonl').open('xb') as journal:
            for path in io.metadata_paths(spec):
                journal.write(io.encode(dict(path=path,sha256=spec['bindings'][path],role='FROZEN_LAYOUT_METADATA')));journal.flush();admitted.add(io.resolved(path))
                try:values.append(io.load(path))
                finally:admitted.remove(io.resolved(path))
        shape=values[0] if spec['owned'] else dict(split=values[0],folds=values[1]['folds'])
        data=io.read_archive(out+'/producer.json.gz',pr['outputs'][out+'/producer.json.gz']);packet=io.load(out+'/producer_definitions.json')
        raw=io.resolved(out+'/producer_generations.jsonl.gz').read_bytes();assert hashlib.sha256(raw).hexdigest()==sources[order[1]]
        with io.resolved(out+'/verification_progress.jsonl').open('xb') as progress:
            def checkpoint(row):progress.write(io.encode(row));progress.flush();assert progress.tell()<5*1024**2;budget()
            rebuilt,checks=study.verify_new_output(data,packet,io.generation_rows(raw),shape['split'],shape['folds'],True,budget,checkpoint,owned=spec['owned'])
        delta=io.compare(rebuilt,data['assessment']);budget()
        result=dict(status='PASS',outcome=data['outcome'],seconds=time.perf_counter()-START,peak_working_set_bytes=peak,original_source_file_admissions=0,protected_source_admissions=0,metadata_reads=io.metadata_paths(spec),maximum_output_delta=delta,typed_and_palette_count_reconstruction=True,source_GEN_and_definition_bytes_preserved=True,new_generations=0,new_model_fits=0,shared_qualified_relation_helper=True,**checks)
        io.write(out+'/independent_verification.json',result);io.write(out+'/verification_finished.json',dict(status='PASS',pid=os.getpid()));print(json.dumps(result),flush=True)
    except BaseException as error:
        import traceback
        io.write(out+'/verification_original_failure.json',dict(status='FAILED',error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),original_source_file_admissions=0,seconds=time.perf_counter()-START,peak_working_set_bytes=peak));raise
if __name__=='__main__':main()
