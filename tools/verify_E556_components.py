from pathlib import Path
import sys,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.copy_text_projection import decode_field
p=load('data/metadata/E556_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E556_output_binding.json')['bindings']);out=Path('results/E556/v1');summary=load(out/'summary.json');exposure=load('data/metadata/E556_component_metadata_exposure.json')
if summary['status']!='COMPLETE_SELECTED_COMPONENT_METADATA_SCOPE':dump(out/'independent_selected_component_audit.json',dict(status='refusal_preserved_not_absence_proof',producer_status=summary['status']));raise SystemExit(0)
tables={};checked=0
for stage in exposure['attempted_selected_fields']:
    allowed=set(stage['allowed_ids']);rows=[];target=False;skip=False;names=[];total=0;seen=0
    with tarfile.open(p['archive_path'],'r:gz') as archive:
        with archive.extractfile(p['SQL_member']) as stream:
            for ordinal,line in enumerate(iter(lambda:stream.readline(1048577),b''),1):
                total+=len(line);assert len(line)<=1048576 and total<=16777216;value=line.rstrip(b'\r\n')
                if target or skip:
                    if value==b'\\.':target=skip=False;continue
                    if skip:continue
                    raw=value.split(b'\t');assert len(raw)==len(names);selector=decode_field(raw[names.index(stage['selector'])])
                    if selector not in allowed:continue
                    fields={name:selector if name==stage['selector'] else decode_field(raw[names.index(name)]) for name in stage['columns']};rows.append(dict(source_line_ordinal=ordinal,fields=fields));checked+=len(fields);continue
                if value.startswith(b'COPY '):
                    prefix,sep,suffix=value.partition(b' (');assert sep and suffix.endswith(b') FROM stdin;');table=prefix[5:].decode('ascii').removeprefix('public.')
                    if table!=stage['table']:skip=True;continue
                    names=[s.strip('"') for s in suffix[:-len(b') FROM stdin;')].decode('ascii').split(', ')];assert set(stage['columns'])<=set(names) and len(names)==len(set(names));seen+=1;target=True
    saved=load(out/(stage['table']+'_selected_projection.json'));assert seen==1 and not target and not skip and saved['rows']==rows and len(rows)==len({r['fields']['id'] for r in rows});tables[stage['table']]=[r['fields'] for r in rows]
components=tables['digipal_graphcomponent'];assert exposure['attempted_selected_fields'][0]['selector']=='graph_id' and set(exposure['attempted_selected_fields'][0]['allowed_ids'])==set(p['allowed_graph_ids']);links=tables.get('digipal_graphcomponent_features',[]);component_names={r['id']:r['name'] for r in tables.get('digipal_component',[])};feature_names={r['id']:r['name'] for r in tables.get('digipal_feature',[])}
if not components:assert len(exposure['attempted_selected_fields'])==1 and not summary['component_names_requested'] and not summary['feature_names_requested']
else:
    assert set(component_names)=={r['component_id'] for r in components};assert set(next(s['allowed_ids'] for s in exposure['attempted_selected_fields'] if s['table']=='digipal_component'))==set(component_names);assert set(next(s['allowed_ids'] for s in exposure['attempted_selected_fields'] if s['table']=='digipal_graphcomponent_features'))=={r['id'] for r in components}
    if links:assert set(feature_names)=={r['feature_id'] for r in links}
saved=load(out/'selected_graph_feature_readiness.json');assert [r['graph_id'] for r in saved]==p['allowed_graph_ids'];ready=0
for row in saved:
    expected=[]
    for c in components:
        if c['graph_id']==row['graph_id']:expected.append(dict(graphcomponent_id=c['id'],component_id=c['component_id'],component_name=component_names[c['component_id']],features=[dict(feature_id=f['feature_id'],feature_name=feature_names[f['feature_id']]) for f in links if f['graphcomponent_id']==c['id']]))
    has_features=any(e['features'] for e in expected);assert row['components']==expected and row['has_component']==bool(expected) and row['has_linked_feature']==has_features;ready+=bool(expected) and has_features
assert summary['component_records']==len(components) and summary['linked_feature_records']==len(links) and summary['P1']==bool(components) and summary['P2']==(bool(links) if components else 'NOT_EVALUATED') and summary['P3']==(ready==len(p['allowed_graph_ids']));dump(out/'independent_selected_component_audit.json',dict(status='pass_selected_metadata_availability',selected_source_fields_checked=checked,selected_graphs_checked=len(saved),independent_selector_source_field_and_link_count_logic=True,shared_COPY_unescape_and_tar_gzip_disclosed=True,no_new_pixels_views_or_protected_values=True,availability_not_physical_component_truth=True))
