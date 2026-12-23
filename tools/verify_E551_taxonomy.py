from pathlib import Path
import sys,tarfile,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.copy_text_projection import decode_field
p=load('data/metadata/E551_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E551_output_binding.json')['bindings']);out=Path('results/E551/v1');summary=load(out/'summary.json')
if summary['status']!='COMPLETE_SELECTED_LINEAGE':dump(out/'independent_source_lineage_audit.json',dict(status='refusal_preserved_no_complete_lineage_claim',producer_status=summary['status']));raise SystemExit(0)
allowed={r['graph_id'] for r in p['annotations']};tables={};fields_checked=0
for stage in p['stages']:
    table=stage['table'];saved=load(out/(table+'_selected_projection.json'));rows=[];active=False;skip=False;names=[];total=0;seen=0
    with tarfile.open(p['archive_path'],'r:gz') as archive:
        with archive.extractfile(p['SQL_member']) as stream:
            for ordinal,line in enumerate(iter(lambda:stream.readline(1048577),b''),1):
                total+=len(line);assert len(line)<=1048576 and total<=16777216;value=line[:-1] if line.endswith(b'\n') else line;value=value[:-1] if value.endswith(b'\r') else value
                if active or skip:
                    if value==b'\\.':active=skip=False;continue
                    if skip:continue
                    raw=value.split(b'\t');assert len(raw)==len(names);identity=decode_field(raw[names.index('id')])
                    if identity not in allowed:continue
                    selected={name:identity if name=='id' else decode_field(raw[names.index(name)]) for name in stage['columns']};rows.append(dict(source_line_ordinal=ordinal,fields=selected));fields_checked+=len(selected);assert len(rows)<=10000;continue
                if value.startswith(b'COPY '):
                    before,sep,after=value.partition(b' (');assert sep and after.endswith(b') FROM stdin;');name=before[5:].decode('ascii').removeprefix('public.')
                    if name!=table:skip=True;continue
                    tokens=after[:-len(b') FROM stdin;')].decode('ascii').split(', ');names=['default' if s=='"default"' else s for s in tokens];assert all(re.fullmatch('[a-z_][a-z_0-9]*',s) for s in names) and len(set(names))==len(names) and set(stage['columns'])<=set(names);seen+=1;assert seen==1;active=True
    assert not active and not skip and seen==1 and rows==saved['rows'] and saved['allowed_ids']==sorted(allowed);ids=[r['fields']['id'] for r in rows];assert len(ids)==len(set(ids)) and set(ids)==allowed;tables[table]={r['fields']['id']:r['fields'] for r in rows}
    if stage['foreign'] is not None:allowed={r['fields'][stage['foreign']] for r in rows};assert all(type(s) is str and s.isascii() and s.isdecimal() for s in allowed)
saved_rows=load(out/'selected_category_lineage.json');assert len(saved_rows)==len(p['annotations'])==15
for annotation,row in zip(p['annotations'],saved_rows):
    graph=tables['digipal_graph'][annotation['graph_id']];idiograph=tables['digipal_idiograph'][graph['idiograph_id']];allograph=tables['digipal_allograph'][idiograph['allograph_id']];character=tables['digipal_character'][allograph['character_id']];expected=dict(annotation_id=annotation['id'],image_id='210',graph_id=graph['id'],idiograph_id=idiograph['id'],allograph_id=allograph['id'],allograph_name=allograph['name'],character_id=character['id'],character_name=character['name'],source_taxonomy_not_primitive_unit_truth=True);assert row==expected
by_id={r['annotation_id']:r for r in saved_rows};a=[(by_id[s]['allograph_id'],by_id[s]['character_id']) for s in ['1601','1602','1603']];b=[(by_id[s]['allograph_id'],by_id[s]['character_id']) for s in ['1429','1431']];assert summary['P1'] is True and summary['P2']==(len(set(a))==len(set(b))==1 and a[0][1]!=b[0][1]);counts={}
for row in saved_rows:counts[row['character_name']]=counts.get(row['character_name'],0)+1
assert counts==summary['character_label_counts'];exposure=load('data/metadata/E551_category_unblinding_exposure.json');assert exposure['new_manual_views']==0 and exposure['prior_visual_observations_unchanged'];dump(out/'independent_source_lineage_audit.json',dict(status='pass',selected_source_fields_checked=fields_checked,annotation_lineages_checked=15,independent_byte_selector_and_foreign_join_logic=True,production_projector_or_join_imported=False,shared_COPY_unescape_and_tar_gzip_disclosed=True,protected_values_not_decoded=True,prior_visual_observations_unchanged=True))
