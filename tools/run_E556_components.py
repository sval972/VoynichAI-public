from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.train_copy_projection import project_training_copy
from src.corpus.selected_taxonomy_projection import project,index_exact
p=load('data/metadata/E556_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E556/v1');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_selected_component_projection'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 3 tests' in q.stderr;attempted=[]
def selected(table,columns,selector,allowed):
    attempted.append(dict(table=table,columns=columns,selector=selector,allowed_ids=sorted(allowed)))
    with tarfile.open(p['archive_path'],'r:gz') as archive:
        with archive.extractfile(p['SQL_member']) as stream:r=project_training_copy(stream,table,columns,selector,allowed) if selector!='id' else project(stream,table,columns,allowed)
    ids=[row['fields']['id'] for row in r['rows']];assert len(ids)==len(set(ids));dump(out/(table+'_selected_projection.json'),r);return r
try:
    components=selected('digipal_graphcomponent',['id','graph_id','component_id'],'graph_id',set(p['allowed_graph_ids']));rows=[r['fields'] for r in components['rows']];links=[];names={};features={}
    if rows:
        component_ids={r['component_id'] for r in rows};assert all(type(s) is str and s.isascii() and s.isdecimal() for s in component_ids);component_names=selected('digipal_component',['id','name'],'id',component_ids);names=index_exact(component_names,component_ids);feature_links=selected('digipal_graphcomponent_features',['id','graphcomponent_id','feature_id'],'graphcomponent_id',{r['id'] for r in rows});links=[r['fields'] for r in feature_links['rows']]
        if links:
            feature_ids={r['feature_id'] for r in links};assert all(type(s) is str and s.isascii() and s.isdecimal() for s in feature_ids);feature_names=selected('digipal_feature',['id','name'],'id',feature_ids);features=index_exact(feature_names,feature_ids)
    per_graph=[]
    for identity in p['allowed_graph_ids']:
        entries=[]
        for r in rows:
            if r['graph_id']!=identity:continue
            associated=[x for x in links if x['graphcomponent_id']==r['id']];entries.append(dict(graphcomponent_id=r['id'],component_id=r['component_id'],component_name=names[r['component_id']]['name'],features=[dict(feature_id=x['feature_id'],feature_name=features[x['feature_id']]['name']) for x in associated]))
        per_graph.append(dict(graph_id=identity,components=entries,has_component=bool(entries),has_linked_feature=any(e['features'] for e in entries)))
    dump(out/'selected_graph_feature_readiness.json',per_graph);summary=dict(status='COMPLETE_SELECTED_COMPONENT_METADATA_SCOPE',P1=bool(rows),P2=bool(links) if rows else 'NOT_EVALUATED',P3=all(r['has_component'] and r['has_linked_feature'] for r in per_graph),selected_graphs=len(per_graph),component_records=len(rows),linked_feature_records=len(links),component_names_requested=bool(rows),feature_names_requested=bool(links),no_spatial_part_masks_or_unit_truth=True)
except Exception as error:summary=dict(status='REFUSED_SELECTED_COMPONENT_METADATA',P1='NOT_EVALUATED',P2='NOT_EVALUATED',P3='NOT_EVALUATED',error=dict(type=type(error).__name__,message=str(error)),attempted_tables=attempted)
dump(out/'summary.json',summary);target=Path('data/metadata/E556_component_metadata_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),annotation_ids=[r['annotation_id'] for r in p['annotations']],attempted_selected_fields=attempted,source_author_labels_only_not_native_word_readings=True,new_manual_views=0,new_pixel_decode=False,hand_scribe_notes_displaylabel_fields_not_decoded=True));print(summary,flush=True)
