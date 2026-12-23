"""First same-marginal fullgroup word-extent dependence comparison."""
import sys,time,json,gzip,hashlib,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1124_inputs import load,sha
from tools.E1129_inputs import verify,records,grouped
from src.statistics.shared_word_extent import evaluate
from src.statistics.shared_extent_evaluation import summarize,decision
OUTPUT_BYTES=0
def save(p,data):
    global OUTPUT_BYTES
    with (R/p).open('xb') as f:f.write(data)
    if p.startswith('results/E1129/'):OUTPUT_BYTES+=len(data)
def write(p,x):save(p,(json.dumps(x,indent=2)+'\n').encode())
def gzwrite(p,x):save(p,gzip.compress(json.dumps(x,separators=(',',':')).encode(),mtime=0))
def main():
    start=time.monotonic();reg=load('data/metadata/E1129_preregistration.json');manifest=load('results/E1128/manifest.json')
    for packet in (reg,manifest,load('data/metadata/E1128_code_freeze.json')):verify(packet)
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests',pattern='test_shared_word_extent.py'));assert tests.wasSuccessful()
    paths=['src/statistics/shared_word_extent.py','src/statistics/shared_extent_evaluation.py','tools/E1129_inputs.py','tools/E1129_extent_oracle.py',
        'tools/run_E1129.py','tools/audit_E1129.py','tests/test_shared_word_extent.py']
    write('data/metadata/E1129_code_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_native_joint_count_densities=True,tests=tests.testsRun,bindings={p:sha(p) for p in paths}))
    out=R/'results/E1129/v1';out.mkdir(parents=True,exist_ok=False);completed=0;nlines=0
    write('results/E1129/v1/started.json',dict(utc=datetime.now(timezone.utc).isoformat(),derived_TRAIN_only=True,new_parameter_fit=False,exact_same_line_marginals=True,executable=sys.executable))
    def budget():
        assert time.monotonic()-start<reg['phase_seconds'],'900-second phase cap'
        assert OUTPUT_BYTES<reg['output_cap_bytes'],'32MiB output cap'
    try:
        summaries=[]
        for view in ('ZL_EVA','IT_EVA'):
            folder=f'results/E1129/v1/{view}';(R/folder).mkdir();source=records(view,manifest);groups=grouped(source);rows=[]
            for index,(group,rs) in enumerate(groups.items()):
                excess=[r['k']-3 for r in rs];score=evaluate(excess,rs[0]['mu'],[r['full_log'] for r in rs],[r['count_log'] for r in rs])
                identity=dict(group=group,fold=rs[0]['fold'],lines=len(rs),glyphs=sum(r['l'] for r in rs));result=dict(**identity,source_rows=rs,excess_counts=excess,score=score)
                gzwrite(f'{folder}/group_{index}.json.gz',result);rows.append(dict(**identity,score=score));completed+=1;nlines+=len(rs);budget()
            s=summarize(rows);s.update(configuration=view,max_group_accounting_residual=max(abs(r['score']['accounting_residual']) for r in rows),
                max_full_count_gain_residual=max(abs(r['score']['full_group_gain_residual']) for r in rows),max_original_marginal_residual=max(abs(r['score']['count_reference_residual']) for r in rows))
            write(f'{folder}/summary.json',s);summaries.append(s);print(view,'allgroups scored',len(groups),len(source),round(time.monotonic()-start,2),flush=True)
        outcome=decision(summaries);write('results/E1129/v1/summary.json',dict(outcome=outcome,configurations=summaries));budget()
        write('results/E1129/v1/complete.json',dict(complete=True,outcome=outcome,completed_groups=completed,completed_lines=nlines,seconds=time.monotonic()-start))
        write('results/E1129/production_output_freeze.json',dict(bindings={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()}));budget()
        print('E1129 production',outcome,completed,nlines,round(time.monotonic()-start,2),flush=True)
    except BaseException as error:
        write('results/E1129/v1/FAILED.json',dict(type=type(error).__name__,message=str(error),completed_groups=completed,completed_lines=nlines,seconds=time.monotonic()-start,original_partial=True));raise
if __name__=='__main__':main()
