"""One original-source pass/phase, independent fit audit, no query effects."""
import sys,time,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1174_io import *
from src.statistics.nonempty_train_rows import project
from src.statistics.unconditioned_rows import Base
from tools.unconditioned_rows_oracle import OracleBase,validate_projection

def main(audit=False):
    start=time.monotonic();reg=authorize1();phase='auditor' if audit else 'producer';reader=None
    if audit:code_check(load(f'{OUT1}/source_fit_output_freeze.json')['bindings'])
    def budget():assert time.monotonic()-start<300 and sum(p.stat().st_size for p in (R/OUT1).rglob('*') if p.is_file())<128*1024**2,'Source/fit phase cap'
    def output(p,x,z=False):
        if audit:assert json.loads(json.dumps(x))==(readgz(p) if z else load(p)),p
        else:write(p,x,z)
        budget()
    try:
        reader=OriginalReader(phase,reg);raw=reader.read('results/E719/v1/TRAIN_source_rows.jsonl.gz');old={v:reader.read(f'results/E1165/v1/{v}/frame.json.gz') for v in ('ZL_EVA','IT_EVA')}
        split=load('data/metadata/folio_split.json');folds=load('data/metadata/E005_development_folds.json')['folds']
        if audit:
            packet=readgz(f'{OUT1}/projection.json.gz');validate_projection(raw,old,split,folds,packet)
        else:packet=project(raw,old,split,folds)
        output(f'{OUT1}/projection.json.gz',packet,True);del raw,old;models={};templates={}
        if packet['ready']:
            for view,rows in packet['frames'].items():
                output(f'{OUT1}/{view}/frame.json.gz',rows,True);models[view]={};templates[view]=[]
                for r in rows:templates[view].append({k:r[k] for k in ('source_index','locus','page','group','fold')})
                for fold in range(5):
                    fit=[r for r in rows if r['fold']!=fold];query=[r for r in rows if r['fold']==fold];fg=sorted({r['group'] for r in fit});qg=sorted({r['group'] for r in query});assert fg and qg and not set(fg)&set(qg)
                    base=(OracleBase if audit else Base)([r['line'] for r in fit]);compiled=compile_base(base)
                    models[view][str(fold)]=dict(fold=fold,fit_groups=fg,query_groups=qg,fit_lines=len(fit),query_lines=len(query),**compiled);budget()
                print(phase,view,'source support',packet['support'][view],'five fits ready',round(time.monotonic()-start,2),flush=True)
            output(f'{OUT1}/TRAIN_models.json.gz',dict(views=models,parameter_only=True,first_law_fixed=True,concentration=20,all_otherfold=True),True)
            output(f'{OUT1}/generator_templates.json',dict(views=templates,template_fields=['source_index','locus','page','group','fold'],query_K_glyphs_firstword_or_strings_present=False))
        status='SOURCE_FITS_READY_FOR_COST_QUALIFICATION' if packet['ready'] else 'UNASSESSABLE_NONEMPTY_SOURCE_SUPPORT'
        receipt=dict(status=status,support=packet['support'],new_fits=len(models)*5,seconds=time.monotonic()-start,named_original_sources=len(reader.seen),original_decoded_bytes=reader.total,query_effects_or_native_cohorts_computed=False,raw_original_files_or_teachers_followed=False)
        if audit:
            oldreceipt=load(f'{OUT1}/source_fit_complete.json');assert all(receipt[k]==v for k,v in oldreceipt.items() if k!='seconds');write(f'{OUT1}/source_fit_audit.json',dict(audit='PASS',**receipt))
        else:
            write(f'{OUT1}/source_fit_complete.json',receipt);write(f'{OUT1}/source_fit_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/OUT1).rglob('*') if p.is_file()}))
        print('E1174',phase,status,flush=True)
    except BaseException as e:
        write(f'{OUT1}/{phase}_source_fit_original_failure.json',dict(type=type(e).__name__,message=str(e),seconds=time.monotonic()-start,original_partial=True,original_sources_read=[] if reader is None else sorted(reader.seen),unread_passes_retired=True));raise
if __name__=='__main__':main(audit='--audit' in sys.argv)
