"""Qualify calibration signs, old weighting identity, guards and native dispatch."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2226 as run
from tools import E2226_verify as verifier
from tools.E2222_qualify import rejects


def cases(hits):
    return {view:{(width,1,2):[(str(group),int(position<hits(group)),.02,.05,.06)
        for group in range(30) for position in range(100)] for width in range(3,9)} for view in run.study.VIEWS}


def small_result(cells):
    keys,support=run.study.matching.prior.common_support(cells)
    for view,row in support.items():
        row.update(all_unknown=row['eligible'],no_pool=0,uncertain_mass_edge=0,unmatched=row['eligible']-row['targets'])
    groups=run.study.group_aggregates(cells,keys) if all(row['passes'] for row in support.values()) else {}
    resampling={}
    summaries={}
    if groups:
        for ci,views in enumerate((run.study.VIEWS[:2],run.study.VIEWS[2:])):
            packet=run.study.bootstrap(groups,views,2226000+ci)
            resampling['native' if ci==0 else 'readable']=packet
            summaries.update(packet['summaries'])
    return dict(outcome=run.study.decide(support,summaries),support=support,common_cells=[list(key) for key in keys],
        cells=run.study.compact_cells(cells),group_aggregates=groups,resampling=resampling,summaries=summaries)


def entrypoint_check():
    freeze='f'*40
    encoded=b'{"source_free":true}\n'
    original=(run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv)
    calls=[]
    def command(arguments,**kwargs):
        if arguments==['git','rev-parse','HEAD']:
            return freeze+'\n'
        assert arguments[:2]==['git','show']
        path=arguments[2].split(':',1)[1]
        assert path in (run.REG,run.CODE,run.PROTOCOL)
        return encoded if path==run.REG else (ROOT/path).read_bytes()
    def digest(path):
        return sha256(encoded).hexdigest() if Path(path).resolve()==(ROOT/run.REG).resolve() else original[4](path)
    def forbidden(*args,**kwargs):
        raise AssertionError('Original input opening attempted')
    def phase(path,expected,out,audit,commit,owned=False):
        assert (path,expected)==next(iter(run.SOURCE.items())) and out==run.OUT and commit==freeze and not owned
        calls.append('auditor' if audit else 'producer')
        return dict(status='SOURCE_FREE_SENTINEL',audit=audit,actual_input_admissions=0)
    try:
        run.load=lambda path:dict(source=run.SOURCE,bindings={},qualification='fake') if path==run.REG else dict(status='COMPLETE',freeze_commit=freeze,outputs={}) if path.endswith('/producer_complete.json') else dict(status='PASS')
        run.subprocess.check_output,run.files.digest=command,digest
        run.read_archive,run.run_once=forbidden,phase
        for audit in (False,True):
            sys.argv=[run.CODE,'--freeze-commit',freeze]+(['--audit'] if audit else [])
            output=StringIO()
            with redirect_stdout(output):
                run.main()
            assert json.loads(output.getvalue())==dict(status='SOURCE_FREE_SENTINEL',audit=audit,actual_input_admissions=0)
    finally:
        run.load,run.run_once,run.read_archive,run.subprocess.check_output,run.files.digest,sys.argv=original
    return calls


def main():
    start=time.monotonic()
    maximum=[0.,'']
    branches=[]
    for hit_function,wanted in ((lambda group:2,'LEARNED_RECALL_OVERPREDICTS_UNFAMILIAR_RETURNS'),
        (lambda group:10,'LEARNED_RECALL_UNDERPREDICTS_UNFAMILIAR_RETURNS'),
        (lambda group:5,'LEARNED_RECALL_WITHIN_RETURN_MARGIN'),
        (lambda group:1 if group%2 else 9,'OPEN_OR_MIXED_CURRENT_RECALL')):
        result=small_result(cases(hit_function))
        assert result['outcome']==wanted
        proof=verifier.rebuild(result)
        assert proof['support_gate']
        branches.append(wanted)
        maximum=run.compare(result['summaries'],{view:packet['summaries'][view]
            for packet in result['resampling'].values() for view in packet['summaries']},'summary_identity',maximum)
    data=cases(lambda group:2)
    data['dipl']={key:rows[:4] for key,rows in data['dipl'].items()}
    result=small_result(data)
    assert result['outcome']=='UNASSESSABLE_CURRENT_RECALL_OVERLAP'
    assert verifier.rebuild(result)['support_gate'] is False
    branches.append(result['outcome'])
    data=cases(lambda group:2)
    keys,_=run.study.matching.prior.common_support(data)
    groups=run.study.group_aggregates(data,keys)
    new=run.study.bootstrap(groups,run.study.VIEWS[:2],2226000)
    old=run.study.matching.paired({view:groups[view]['EXACT'] for view in run.study.VIEWS[:2]},2226000,False)
    assert new['indices']==old['indices']
    for view in run.study.VIEWS[:2]:
        values=new['summaries'][view]['EXACT']
        reference=old['summaries'][view]
        maximum=run.compare([values['mean'],*values['range'],values['observed'],values['predicted']],
            [reference['mean'],reference['low'],reference['high'],reference['observed'],reference['expected']],
            'old_estimator_identity',maximum)
    sampling,indices=run.study.paired_indices({'a':[1.,0.],'b':[0.,1.]},2226002)
    assert sampling['rejected']>0 and sampling['valid_draws']==2000
    assert all(set(row)=={0,1} for row in indices.tolist())
    boundary_checks=0
    for edge in run.study.EDGES:
        for displacement in (-1e-11,0.,1e-11):
            assert run.study.select_cell(512,512,edge+displacement) is None
            assert run.study.select_cell(512,512,edge+displacement,True) is None
            boundary_checks+=1
    for band,mass in enumerate((.0005,.005,.05,.2)):
        for count in (1,2,3,512):
            assert run.study.select_cell(3,count,mass)==run.study.select_cell(3,count,mass,True)==(3,min(count,3),band)
            boundary_checks+=1
    archive=run.read_archive(run.OWNED_SOURCE,run.OWNED_SHA)
    assert run.study.projected(archive,True)
    guards=0
    for change in (dict(unfamiliar_cohort_only=False),dict(changed_model_parameters=1),dict(new_rate_searches=1),
        dict(new_generations=1),dict(supplied_widths_counts_alphabet_layout=False),dict(old_native_historical_TOTAL_identity_checks=False)):
        rejects(lambda:run.study.projected(dict(archive,**change),True))
        guards+=1
    for corpus in ('native','readable'):
        bad=dict(archive)
        bad[corpus]=dict(archive[corpus],protected_access=True)
        rejects(lambda:run.study.projected(bad,True))
        guards+=1
        bad[corpus]=dict(archive[corpus],source_role='WRONG')
        rejects(lambda:run.study.projected(bad,True))
        guards+=1
    proof=dict(status='PASS',actual_input_admissions=0,branches=branches,guards=guards,
        old_standardization_and_shared_indices_match=True,zero_weight_draw_rejections=sampling['rejected'],
        native_entrypoint_branches=entrypoint_check(),boundary_checks=boundary_checks,maximum_delta=maximum,seconds=time.monotonic()-start)
    destination=sys.argv[sys.argv.index('--output')+1] if '--output' in sys.argv else run.OUT+'/preparation/small/qualification.json'
    run.write(destination,proof)
    print(json.dumps(proof))


if __name__=='__main__':
    main()
