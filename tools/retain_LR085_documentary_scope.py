from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR085_preregistration.json')['bindings'])
paths=sorted(Path('literature/raw/LR085').glob('*.json'));assert len(paths)==3
records=[load(p) for p in paths]
queries=sum(len(r['args'].get('search_query',[])) for r in records);opens=sum(len(r['args'].get('open',[])) for r in records)
assert queries==2 and opens==3
a,b=records[1]['result'],records[2]['result'];assert isinstance(a,str) and isinstance(b,str)
for text in ['Plant names exactly reproduce the orthography of the manuscript.','f. 05r','ἴρις ἰλλϋρική','ἄκορον','1.001','1.002','16th century, 3rd quarter','1461','Internal Error']:assert text in a,text
for text in ['HARVARD UNIVERSITY','f. 53r, 3','f. 13v, 1 and 3','1.001 ἴρις ἰλλϋρική','1.002 ἄκορον']:assert text in b,text
out=Path('results/LR085/v1');out.mkdir(parents=True,exist_ok=False)
dump(out/'tool_representation_retention.json',dict(utc=datetime.now(timezone.utc).isoformat(),records=[dict(path=p.as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in paths],queries=queries,page_opens=opens,queries_unused=2,page_opens_unused=1,budget_closed=True,images_requested=0,pixels_viewed=0,retention_kind='Exact selected web-tool returned representation, not original HTTP body',all_new_native_exposure=False))
dump(out/'selected_documentary_entries.json',dict(source_url='https://medimanus.chs.harvard.edu/app/en/phyteikon/plantrep-2180',source_record_sha256=sha(paths[1]),source_tail_record_sha256=sha(paths[2]),manuscript='Paris, Bibliotheque nationale de France, graecus 2180',selection='First listed folio, first two listed slots, before pixels and without selecting botanical resemblance',entries=[dict(folio='05r',slot=1,documented_greek='ἴρις ἰλλϋρική',documented_transliteration='iris illurikê',documented_dioscorides='1.001'),dict(folio='05r',slot=2,documented_greek='ἄκορον',documented_transliteration='akoron',documented_dioscorides='1.002')],slot_semantics='Reserved plant-representation area, not asserted drawing count',text_truth_layer='Scholarly web index claims manuscript spelling and supplies chapter associations; actual caption/header locations not independently checked',taxonomic_truth_supplied=False,complete_index_admitted_as_training_corpus=False,G1='PRIMARY_INSTITUTIONAL_RECORD_WITH_UNRESOLVED_DATE_CONFLICT',G2='DOCUMENTED_FOLIO_SLOT_ENTRY_ASSOCIATION_NO_PIXEL_VERIFICATION',G3='DOCUMENTARY_ENTRY_TEXT_CANDIDATE_READY_PHYSICAL_CAPTION_UNVERIFIED',G4='DIGITAL_FOLIO_LINKS_DECLARED_NO_EXPLICIT_ASSET_ROUTE_OR_RIGHTS_VERIFIED',overall='DOCUMENTARY_CANDIDATE_FOUND_NOT_IMAGE_CONTROL_READY',conflicts_preserved=['1481 traditional date and 1461 watermark comparator versus asserted 16th-century third quarter; no correction inferred','Juniper-named Greek entry has f52r in folio/alphabetical lists and f53r in chapter list; not selected','Mandragora slot pair differs between lists; not selected'],morgan='Search excerpt retained; primary open Internal Error; no retry or adoption',no_voynich_anchor=True))
dump(Path('data/metadata/LR085_documentary_output_freeze.json'),dict(bindings={p.as_posix():sha(p) for p in paths+[out/'tool_representation_retention.json',out/'selected_documentary_entries.json']},before_any_pixels=True))
print(dict(queries=queries,opens=opens,images=0,documentary_entries=2,ready_for_image_control=False,budget_closed=True))
