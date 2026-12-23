"""Compose owned qualification metadata without opening either source archive."""
from pathlib import Path
import argparse
import hashlib
import json


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--owned-root',required=True)
    args=parser.parse_args();root=Path.cwd();owned=Path(args.owned_root)
    assert owned.resolve().is_relative_to(root/'results/preparation/20261121_internal_template/owned')
    manifest=json.loads((owned/'builder_complete.json').read_text())
    assert manifest['status']=='COMPLETE' and manifest['native_source_file_admissions']==0
    assert (manifest['records'],manifest['words'],manifest['baseline_cohorts'])==(2257,17676,1672)
    prep=Path('results/preparation/20261121_internal_template')
    q1=json.loads((prep/'qualification1.json').read_text())
    for path,expected in q1['bindings'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,path
    files={p.as_posix() for p in Path('src').rglob('*.py')}
    files.update(q1['bindings'])
    files.update(p.as_posix() for p in Path('tools').glob('internal_template_*.py'))
    files.update(['tools/E2211.py','tools/E2194_span.py','tools/pair_class_accounting.py',
        'tools/prepare_unit_edit_reference.py'])
    files.update(p.as_posix() for p in Path('tests').glob('test_internal_template_*.py'))
    files.update(p.as_posix() for p in Path('tests').glob('test_template_*.py'))
    files.update(['tests/test_hurdle_edge_cells.py','tests/test_hurdle_edge_cells_fast.py'])
    files.update(p.as_posix() for p in Path('experiments').glob('20261121_INTERNAL_TEMPLATE_*.md'))
    files.add('experiments/INTERNAL_TEMPLATE_IDENTITY_PROTOCOL_DRAFT.md')
    files.update(p.as_posix() for p in Path('data/metadata').glob('20261121_INTERNAL_TEMPLATE_*.json'))
    files.update([str(owned/'builder_complete.json').replace('\\','/'),
        str(owned/'owned_layout.json').replace('\\','/'),str(prep/'qualification1.json').replace('\\','/'),
        str(prep/'regressions_checkpoint3.json').replace('\\','/')])
    files.update(manifest['reference_text_outputs'])
    assert not set(files).intersection(manifest['sources'])
    # All input-body identities come from the builder's sealed receipt. The
    # producer and auditor, not this metadata composer, admit the new archives.
    spec=dict(owned=True,status='OWNED_FROZEN',source_role='OWNED_INVENTED_INTERNAL_TEMPLATE_IDENTITY',
        id='OWNED_INTERNAL_TEMPLATE_FULL',owned_root=owned.as_posix(),out=(owned/'study').as_posix(),
        layout=(owned/'owned_layout.json').as_posix(),owned_reference_manifest=(owned/'builder_complete.json').as_posix(),
        sources=manifest['sources'],source_order=manifest['source_order'],
        bindings={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in sorted(files)},
        original_native_source_file_admissions=0,cohorts=19,full_owned_new_cohorts=5016,
        full_owned_reference_cohorts=1672,technical_corrections_used=1,
        limits=dict(seconds=12000,memory_bytes=768*1024**2,payload_bytes=64*1024**2,
            generation_bytes=128*1024**2,package_bytes=512*1024**2,progress_bytes=5*1024**2),
        conservative_cost_multiplier=1.5,scientific_protocol='experiments/INTERNAL_TEMPLATE_IDENTITY_PROTOCOL_DRAFT.md')
    path=owned/'owned_spec.json'
    with path.open('x',encoding='utf-8') as f:json.dump(spec,f,sort_keys=True,indent=2);f.write('\n')
    print('OWNED_SPEC_READY',path,'bindings',len(spec['bindings']),'native_source_admissions',0)


if __name__=='__main__':main()
