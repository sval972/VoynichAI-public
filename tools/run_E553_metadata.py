from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,tarfile
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.selected_taxonomy_projection import project,index_exact,references
from src.corpus.selected_lineage_scope import join_selected
p=load('data/metadata/E553_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E553/metadata');out.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_selected_lineage_scope'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr;allowed={r['graph_id'] for r in p['annotations']};projections={}
for stage in p['stages']:
    with tarfile.open(p['archive_path'],'r:gz') as archive:
        with archive.extractfile(p['SQL_member']) as stream:projection=project(stream,stage['table'],stage['columns'],allowed)
    dump(out/(stage['table']+'_selected_projection.json'),projection);index_exact(projection,allowed);projections[stage['table']]=projection;allowed=references(projection,stage['foreign'])
rows=join_selected(p['annotations'],projections,{c['image_id'] for c in p['cases']});dump(out/'selected_lineages.json',rows);cases=[]
for case in p['cases']:
    targets=sorted([r['annotation_id'] for r in rows if r['image_id']==case['image_id'] and r['character_id']==p['target_character_id']],key=int);cases.append(dict(image_id=case['image_id'],page=case['page'],all_matching_target_annotation_ids=targets,selected_target_annotation_ids=targets[:p['target_limit_per_image']],source_acquisition_requested=bool(targets)))
dump(out/'fixed_target_coverage.json',cases);total=sum(len(c['all_matching_target_annotation_ids']) for c in cases);dump(out/'summary.json',dict(status='COMPLETE_SELECTED_METADATA_LINEAGE',P1=len(rows)==p['P1_lineage_rows'],P2=total>=p['P2_minimum_target_annotations'],lineage_rows=len(rows),all_target_annotations=total,selected_target_annotations=sum(len(c['selected_target_annotation_ids']) for c in cases),requested_source_images=sum(c['source_acquisition_requested'] for c in cases),no_new_native_pixels_or_categorynames_or_manual_views=True));target=Path('data/metadata/E553_metadata_exposure.json');assert not target.exists();dump(target,dict(utc=datetime.now(timezone.utc).isoformat(),image_ids=[c['image_id'] for c in p['cases']],original_TRAIN_groups=sorted({c['folio_group'] for c in p['cases']}),annotation_ids=[r['id'] for r in p['annotations']],fields='Selectedgraph/idiograph/allograph IDs and links only, no names/writer/text',new_manual_views=0,no_native_image_pixels=True))
