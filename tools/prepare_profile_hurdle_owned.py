"""New owned copies of completed invented outputs; no manuscript source intake."""
import argparse,gzip,hashlib,json
from pathlib import Path

R=Path(__file__).resolve().parents[1]
OLD=R/'results/preparation/20261121_internal_template/owned/20261121_1054'


def main():
    p=argparse.ArgumentParser();p.add_argument('--name',required=True);args=p.parse_args()
    assert args.name.replace('_','').isalnum()
    root=R/'results/preparation/20261121_profile_hurdle/owned'/args.name
    root.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((OLD/'study/producer_complete.json').read_text())
    oldspec=json.loads((OLD/'owned_spec.json').read_text())
    assert receipt['owned'] is True and receipt['status']=='COMPLETE'
    copied={};decoded={}
    for name in ('producer','producer_models'):
        old=OLD/'study'/(name+'.json.gz');relative=old.relative_to(R).as_posix()
        raw=old.read_bytes();assert hashlib.sha256(raw).hexdigest()==receipt['outputs'][relative]
        target=root/(('archive' if name=='producer' else 'models')+'.json.gz')
        with target.open('xb') as f:f.write(raw)
        copied[target.relative_to(R).as_posix()]=hashlib.sha256(raw).hexdigest()
        decoded[name]=json.loads(gzip.decompress(raw))
    data=decoded['producer'];assert data['source_role']=='DERIVED_TRAIN_INTERNAL_TEMPLATE_IDENTITY'
    assert data['protected_access'] is False
    oldlayout=R/oldspec['layout'];layout_bytes=oldlayout.read_bytes()
    with (root/'layout.json').open('xb') as f:f.write(layout_bytes)
    layout=json.loads(layout_bytes)
    definition=dict(role='OWNED_INVENTED_PROFILE_CLASSGROUP_DEFINITION',views={},native=False,
                    native_class_definition_used=False)
    for v,x in data['views'].items():
        groups=sorted({r['group'] for r in x['frames']})
        assert all(g.startswith('OWN') and layout['split'][g]['split']=='train' for g in groups)
        classes={z:[] for z in ('A','B')};unknown=[]
        for g in groups:
            i=int(g.removeprefix('OWN'))
            if i%11==0:unknown.append(g)
            else:classes['A' if i%2==0 else 'B'].append(g)
        definition['views'][v]=dict(train_groups=groups,class_groups=classes,unknown_groups=unknown)
    with (root/'classgroup_definition.json').open('x') as f:json.dump(definition,f,indent=2)
    bindings={}
    # Code and the current scientific drafts are frozen; completed old study
    # bodies are sources only, never unjournaled binding/preflight reads.
    for folder in ('tools','src','tests'):
        for path in (R/folder).rglob('*.py'):
            if any(part in ('.venv','__pycache__') for part in path.parts):continue
            bindings[path.relative_to(R).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    for path in (R/'experiments/20261121_PROFILE_HURDLE_DECISION.md',
                 R/'experiments/PRODUCTIVE_PROFILE_HURDLE_PROTOCOL_DRAFT.md',
                 root/'layout.json',root/'classgroup_definition.json'):
        bindings[path.relative_to(R).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    spec=dict(id='OWNED_PRODUCTIVE_PROFILE',status='OWNED_FROZEN',owned=True,
              owned_root=root.relative_to(R).as_posix(),out=(root/'study').relative_to(R).as_posix(),
              layout=(root/'layout.json').relative_to(R).as_posix(),class_definition=(root/'classgroup_definition.json').relative_to(R).as_posix(),
              source_role='OWNED_INVENTED_PRODUCTIVE_PROFILE_HURDLE',sources=copied,source_order=list(copied),bindings=bindings,
              expected_records=2257,expected_words=17676,expected_view_groups=[43,45],expected_generated_cohorts=5016,
              native_manuscript_admissions=0,hard_seconds=12000,memory_bytes=768*1024**2,package_bytes=512*1024**2)
    with (root/'owned_spec.json').open('x') as f:json.dump(spec,f,indent=2,sort_keys=True)
    with (root/'input_preparation_receipt.json').open('x') as f:
        json.dump(dict(status='OWNED_ONLY_COPIES_READY',new_root=root.relative_to(R).as_posix(),sources=copied,
                       original_invented_parent=OLD.relative_to(R).as_posix(),old_entrypoints_executed=False,
                       manuscript_body_reads=0,bindings=len(bindings)),f,indent=2)
    print(json.dumps(dict(status='OWNED_SPEC_READY',path=(root/'owned_spec.json').relative_to(R).as_posix(),bindings=len(bindings))))


if __name__=='__main__':main()
