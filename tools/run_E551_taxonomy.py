from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import sys,subprocess,tarfile,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.selected_taxonomy_projection import project,index_exact,references,join
p=load('data/metadata/E551_preregistration.json');verify_bindings(p['bindings']);assert load('data/metadata/folio_split.json')['f1']['split']=='train';out=Path('results/E551/v1');out.mkdir(parents=True,exist_ok=False);started=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_selected_taxonomy_projection'],capture_output=True,text=True);(out/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr;allowed={r['graph_id'] for r in p['annotations']};projections={};attempted=[]
try:
    for stage in p['stages']:
        assert time.monotonic()-started<p['maximum_seconds'];attempted.append(dict(table=stage['table'],columns=stage['columns'],allowed_ids=sorted(allowed)))
        with tarfile.open(p['archive_path'],'r:gz') as archive:
            stream=archive.extractfile(p['SQL_member']);assert stream is not None
            with stream:projection=project(stream,stage['table'],stage['columns'],allowed)
        dump(out/(stage['table']+'_selected_projection.json'),projection);index_exact(projection,allowed);projections[stage['table']]=projection
        if stage['foreign'] is not None:allowed=references(projection,stage['foreign'])
    rows=join(p['annotations'],projections);dump(out/'selected_category_lineage.json',rows);by_id={r['annotation_id']:r for r in rows};group_a=[by_id[s] for s in ['1601','1602','1603']];group_b=[by_id[s] for s in ['1429','1431']];consistent=len({r['character_id'] for r in group_a})==len({r['allograph_id'] for r in group_a})==len({r['character_id'] for r in group_b})==len({r['allograph_id'] for r in group_b})==1 and group_a[0]['character_id']!=group_b[0]['character_id'];summary=dict(status='COMPLETE_SELECTED_LINEAGE',P1=len(rows)==15,P2=consistent,selected_annotation_rows=len(rows),character_label_counts=dict(Counter(r['character_name'] for r in rows)),source_category_not_primitive_unit_or_language_truth=True)
except Exception as error:summary=dict(status='REFUSED_SELECTED_LINEAGE',P1=False,P2='NOT_EVALUATED',error=dict(type=type(error).__name__,message=str(error)),attempted_tables=attempted)
summary['seconds']=time.monotonic()-started;dump(out/'summary.json',summary);exposure=Path('data/metadata/E551_category_unblinding_exposure.json');assert not exposure.exists();dump(exposure,dict(utc=datetime.now(timezone.utc).isoformat(),original_TRAIN_group='f1',annotation_ids=[r['id'] for r in p['annotations']],attempted_selected_metadata_fields=attempted,source_graph_and_category_metadata_not_native_token_readings=True,hand_scribe_displaylabel_notes_Unicodepoint_fields_not_decoded=True,prior_visual_observations_unchanged=True,new_manual_views=0));print(summary,flush=True)
