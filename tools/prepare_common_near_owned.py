"""One planned new emitted OWNED seal decode; no actual manuscript source."""
import argparse,gzip,hashlib,json,os,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];START=time.perf_counter()
SOURCE='results/preparation/20261122_all_fit_near/owned/20261122_0155/study/producer_train_models.json.gz'
LAYOUT='results/preparation/20261122_all_fit_near/owned/20261122_0155/layout.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(x):return gzip.compress((json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode(),mtime=0)
def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args();plan=json.loads((R/a.plan).read_text())
    assert plan['status']=='FROZEN_OWNED_BUILDER_PLAN' and plan['source']==SOURCE and plan['layout']==LAYOUT and plan['owned_archive_admissions']==1
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==a.freeze_commit
    assert sha(subprocess.check_output(['git','show',a.freeze_commit+':'+a.plan],cwd=R))==sha((R/a.plan).read_bytes())
    for name,h in plan['bindings'].items():assert sha((R/name).read_bytes())==h,name
    root=R/plan['out'];assert root.is_relative_to(R/'results/preparation/20261122_common_near/owned')
    root.mkdir(parents=True,exist_ok=False)
    allowed={R/SOURCE,R/LAYOUT};opened=set()
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        path=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert path.is_relative_to(root)
            if '+' not in mode and 'r' not in mode:return
        if path.is_relative_to(R):assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll') or path in allowed or path.is_relative_to(root)
    sys.addaudithook(guard)
    def write(name,value,compressed=False):
        with (root/name).open('xb') as f:f.write(blob(value) if compressed else (json.dumps(value,indent=2)+'\n').encode())
    write('builder_started.json',dict(pid=os.getpid(),source=SOURCE,source_admission_recorded_before_open=True,native_sources=0))
    with (root/'builder_source_journal.jsonl').open('xb') as journal:
        journal.write((json.dumps(dict(path=SOURCE,sha256=plan['source_sha256'],role='NEW_EMITTED_OWNED_PREQUERY_TRAIN_SEAL_PRODUCER_INCOMPLETE'))+'\n').encode());journal.flush()
        raw=(R/SOURCE).read_bytes();assert sha(raw)==plan['source_sha256'] and len(raw)<32*1024**2
        decoded=gzip.decompress(raw);assert len(decoded)<64*1024**2;value=json.loads(decoded);del decoded,raw
    assert value['role']=='FROZEN_TRAIN_ALL_FIT_NEAR_MODEL_DEFINITION' and value['global_parameters_sealed_before_protected_read'] and not value['protected_data_in_model_definitions']
    frames=value['training_frames'];packet=value['original_model_packet']
    assert [len(frames[v]) for v in ('ZL_EVA','IT_EVA')]==[682,1575]
    assert [sum(len(r['text'].split(' ')) for r in frames[v]) for v in ('ZL_EVA','IT_EVA')]==[5000,12676]
    assert all(r['group'].startswith('OWN') for rows in frames.values() for r in rows)
    archive=dict(source_role='DERIVED_TRAIN_PROFILE_POLICY_CAPACITY',protected_access=False,raw_frames_preserved=True,new_generation=False,forecasts_inherited_from_qualified_source=True,original_component_forecasts_recomputed=False,owned_fixture_schema_only=True,partial_parent_worker_not_complete_or_audited=True,views={v:dict(frames=rs) for v,rs in frames.items()})
    write('train_archive.json.gz',archive,True);write('train_models.json.gz',packet,True)
    layout_raw=(R/LAYOUT).read_bytes();assert sha(layout_raw)==plan['layout_sha256']
    with (root/'layout.json').open('xb') as f:f.write(layout_raw)
    sources={};order=[]
    for name in ('train_archive.json.gz','train_models.json.gz'):
        path=root/name;rel=path.relative_to(R).as_posix();sources[rel]=sha(path.read_bytes());order.append(rel)
    receipt=dict(status='OWNED_INPUTS_READY',source=SOURCE,source_sha256=plan['source_sha256'],owned_builder_archive_admissions=1,builder_layout_semantic_decodes=0,native_or_protected_admissions=0,source_worker_incomplete=True,source_canonical_TRAIN_seal_complete=True,source_whole_delivery_audit_not_claimed=True,whole_invented_archive_decoded=True,original_rows=2257,original_words=17676,long_cases_preserved=True,sources=sources,source_order=order,seconds=time.perf_counter()-START)
    write('input_preparation_receipt.json',receipt);assert receipt['seconds']<60
    bindings={}
    for folder in ('src','tools','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    paths=[root/'layout.json',root/'input_preparation_receipt.json',R/a.plan]
    paths.extend((R/'results/preparation/20261122_common_near').glob('*'))
    paths.extend((R/'experiments').glob('20261122_COMMON_NEAR_*'))
    paths.extend((R/'reports').glob('20261122_COMMON_NEAR_*'))
    paths.extend((R/'data/metadata').glob('20261122_COMMON_NEAR_*'))
    paths.extend([R/'experiments/20261122_POST_NEAR_TRANSPORT_TRAIN_PRESELECTION.md'])
    for path in paths:
        if path.is_file():bindings[path.relative_to(R).as_posix()]=sha(path.read_bytes())
    spec=dict(id='OWNED_COMMON_CROSSED_PREFIX_NEAR',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),sources=sources,source_order=order,bindings=bindings,role='DERIVED_TRAIN_COMMON_CROSSED_PREFIX_NEAR',baseline_owned_archive_admissions=4,conditional_owned_archive_admissions=2,baseline_owned_layout_decodes=3,conditional_owned_layout_decodes=1,builder_owned_archive_admissions=1,builder_original_source_repeat_allowed=False,one_pure_technical_correction_total=True,hard_seconds=1200,memory_bytes=768*1024**2,main_bytes=32*1024**2,seal_bytes=32*1024**2,package_bytes=128*1024**2)
    write('owned_spec.json',spec);print(json.dumps(dict(status='OWNED_SPEC_READY',spec=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),native_sources=0,owned_builder_admissions=1)),flush=True)
if __name__=='__main__':main()
