"""New bytes from emitted invented MAIN/GEN and reusable definitions; no parsing."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args()
    plan=json.loads((R/a.plan).read_text());assert plan['status']=='FROZEN_OWNED_PALETTE_NEAR_COPY_PLAN'
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==a.freeze_commit
    assert hashlib.sha256(subprocess.check_output(['git','show',a.freeze_commit+':'+a.plan],cwd=R)).hexdigest()==sha(R/a.plan)
    for path,h in plan['bindings'].items():assert sha(R/path)==h,path
    root=(R/plan['out']).resolve();assert root.is_relative_to(R/'results/preparation/20261122_palette_near/owned');root.mkdir(parents=True,exist_ok=False)
    originals={(R/path).resolve() for path in plan['sources']};originals.add((R/plan['layout_source']).resolve());hashing=set()
    def guard(event,args):
        if event!='open' or not args or not isinstance(args[0],(str,bytes,os.PathLike)):return
        path=Path(os.fsdecode(args[0])).resolve();mode=args[1]
        if isinstance(mode,str) and any(c in mode for c in 'wax+'):
            assert path.is_relative_to(root)
            if '+' not in mode and 'r' not in mode:return
        if path.is_relative_to(R):assert path.suffix.lower() in ('.py','.pyc','.pyd','.dll') or path in originals or path in hashing or path.is_relative_to(root),'Unregistered body '+str(path)
    sys.addaudithook(guard);sources={};order=[]
    for (path,h),name in zip(plan['sources'].items(),('main.json.gz','generation.jsonl.gz','definitions.json')):
        raw=(R/path).read_bytes();assert hashlib.sha256(raw).hexdigest()==h
        dest=root/name
        with dest.open('xb') as f:f.write(raw)
        assert sha(dest)==h;sources[dest.relative_to(R).as_posix()]=h;order.append(dest.relative_to(R).as_posix())
    raw=(R/plan['layout_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==plan['layout_sha256']
    with (root/'layout.json').open('xb') as f:f.write(raw)
    receipt=dict(status='NEW_OWNED_COPIES_READY',sources=sources,source_order=order,source_binarycopy_reads=3,layout_binarycopy_reads=1,archive_and_definition_and_layout_semantic_decodes_at_copy=0,native_corpus_or_protected_source_admissions=0,real_reusable_definition_bytes_copied=True,old_generator_and_input_passes_reopened=False)
    with (root/'input_preparation_receipt.json').open('x',encoding='utf8') as f:json.dump(receipt,f,indent=2)
    paths=[]
    for folder in ('src','tools','tests'):paths.extend(p for p in (R/folder).rglob('*.py') if not any(x in ('.venv','__pycache__') for x in p.parts))
    for folder,pattern in [('experiments','20261122_PALETTE_NEAR_*'),('reports','20261122_PALETTE_NEAR_*'),('data/metadata','20261122_PALETTE_NEAR_*')]:paths.extend((R/folder).glob(pattern))
    paths.extend([root/'layout.json',root/'input_preparation_receipt.json',R/a.plan,R/'reports/RESEARCH_CYCLE18_REVIEW_20261122.md']);bindings={}
    for path in paths:
        if not path.is_file():continue
        hashing.add(path.resolve())
        try:bindings[path.relative_to(R).as_posix()]=sha(path)
        finally:hashing.remove(path.resolve())
    spec=dict(id='OWNED_PALETTE_NEAR',owned=True,status='OWNED_FROZEN',owned_root=root.relative_to(R).as_posix(),out=(root/'study').relative_to(R).as_posix(),layout=(root/'layout.json').relative_to(R).as_posix(),sources=sources,source_order=order,bindings=bindings,role='DERIVED_TRAIN_PALETTE_RELATIVE_COUNTS',baseline_owned_source_admissions=6,conditional_owned_source_admissions=6,baseline_owned_layout_decodes=3,conditional_owned_layout_decodes=3,one_pure_technical_correction_total=True,technical_corrections_used=0,hard_seconds=600,memory_bytes=768*1024**2,main_bytes=32*1024**2,generation_copy_bytes=64*1024**2,definition_copy_bytes=64*1024,package_bytes=256*1024**2)
    with (root/'owned_spec.json').open('x',encoding='utf8') as f:json.dump(spec,f,indent=2,sort_keys=True)
    print(json.dumps(dict(status='OWNED_PALETTE_NEAR_SPEC_READY',spec=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings),native_corpus_or_protected_source_admissions=0,semantic_decodes_at_copy=0)))
if __name__=='__main__':main()
