from pathlib import Path
import sys,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.copy_text_projection import decode_field
p=load('data/metadata/E553_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E553_metadata_output_binding.json')['bindings']);out=Path('results/E553/metadata');allowed={r['graph_id'] for r in p['annotations']};tables={};checked=0
for stage in p['stages']:
    selected=[];target=False;skip=False;names=[];seen=0;total=0
    with tarfile.open(p['archive_path'],'r:gz') as archive:
        with archive.extractfile(p['SQL_member']) as stream:
            for ordinal,line in enumerate(iter(lambda:stream.readline(1048577),b''),1):
                total+=len(line);assert len(line)<=1048576 and total<=16777216;value=line.rstrip(b'\r\n')
                if target or skip:
                    if value==b'\\.':target=skip=False;continue
                    if skip:continue
                    raw=value.split(b'\t');assert len(raw)==len(names);identity=decode_field(raw[names.index('id')])
                    if identity not in allowed:continue
                    fields={name:identity if name=='id' else decode_field(raw[names.index(name)]) for name in stage['columns']};selected.append(dict(source_line_ordinal=ordinal,fields=fields));checked+=len(fields);continue
                if value.startswith(b'COPY '):
                    prefix,sep,suffix=value.partition(b' (');assert sep and suffix.endswith(b') FROM stdin;');table=prefix[5:].decode('ascii').removeprefix('public.')
                    if table!=stage['table']:skip=True;continue
                    raw_names=suffix[:-len(b') FROM stdin;')].decode('ascii').split(', ');names=['default' if n=='"default"' else n for n in raw_names];assert len(set(names))==len(names) and set(stage['columns'])<=set(names);target=True;seen+=1
    saved=load(out/(stage['table']+'_selected_projection.json'));assert seen==1 and not target and not skip and saved['rows']==selected and saved['allowed_ids']==sorted(allowed);assert len(selected)==len({r['fields']['id'] for r in selected}) and {r['fields']['id'] for r in selected}==allowed;tables[stage['table']]={r['fields']['id']:r['fields'] for r in selected};allowed={r['fields'][stage['foreign']] for r in selected}
rows=load(out/'selected_lineages.json');assert len(rows)==len(p['annotations'])==32
for annotation,row in zip(p['annotations'],rows):
    graph=tables['digipal_graph'][annotation['graph_id']];idio=tables['digipal_idiograph'][graph['idiograph_id']];allo=tables['digipal_allograph'][idio['allograph_id']];assert row==dict(annotation_id=annotation['id'],image_id=annotation['image_id'],graph_id=graph['id'],idiograph_id=idio['id'],allograph_id=allo['id'],character_id=allo['character_id'])
coverage=load(out/'fixed_target_coverage.json');total=0
for case,saved in zip(p['cases'],coverage):
    expected=sorted([r['annotation_id'] for r in rows if r['image_id']==case['image_id'] and r['character_id']=='42'],key=int);assert saved['image_id']==case['image_id'] and saved['all_matching_target_annotation_ids']==expected and saved['selected_target_annotation_ids']==expected[:3] and saved['source_acquisition_requested']==bool(expected);total+=len(expected)
summary=load(out/'summary.json');assert summary['P1'] is True and summary['P2']==(total>=3) and summary['all_target_annotations']==total;dump(out/'independent_metadata_source_audit.json',dict(status='pass',selected_source_fields_checked=checked,lineages_checked=32,independent_byte_selector_and_foreign_join=True,shared_COPY_unescape_and_tar_gzip_disclosed=True,no_new_image_or_protected_text_or_category_names=True))
