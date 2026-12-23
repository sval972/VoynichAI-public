from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from src.corpus.alto_markup import extract
from src.imaging.qualified_lines import eligibility,component_assignment,ctc_minimum_steps
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E143/v1');r=load('data/metadata/E143_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
source='data/raw/E083_sources/biblia_sample1.xml';image='data/raw/E083_sources/biblia_sample1.jpg';raw=Path(source).read_bytes();lines=extract(raw);geometry=load('results/E141/v1/geometry.json');polygons=load('results/E142/v1/source_polygons.json');groups=component_assignment(geometry['components'],len(lines),geometry['edges']);rows=[]
for i,(line,poly) in enumerate(zip(lines,polygons)):
 e=eligibility(line['strings']);row=dict(index=i,line_id=line['line_id'],source=source,source_sha256=sha(source),image=image,image_sha256=sha(image),original_rectangle=poly['source_raster_box'],mask_path=poly['mask_path'],mask_sha256=poly['mask_sha256'],source_strings=line['strings'],development_group=groups[i],role='fit' if groups[i]==0 else 'development',exposure='whole source image and text previously exposed; adaptive development only',glyph_truth_certified=False,source_support_shared_with_neighbors=True,baseline_all_vertices_inside=poly['baseline_all_vertices_inside'],eligibility=e,CTC_minimum_steps_if_used=ctc_minimum_steps(e['codepoints']) if e['eligible'] else None);rows.append(row)
dump(O/'line_contract.json',rows);summary=dict(source_lines=len(rows),eligible=sum(z['eligibility']['eligible'] for z in rows),excluded=sum(not z['eligibility']['eligible'] for z in rows),groups=[dict(group=g,source_lines=sum(z['development_group']==g for z in rows),eligible=sum(z['development_group']==g and z['eligibility']['eligible'] for z in rows),indices=[z['index'] for z in rows if z['development_group']==g and z['eligibility']['eligible']]) for g in range(2)],eligible_export_alphabet=sorted({n for z in rows if z['eligibility']['eligible'] for n in z['eligibility']['codepoints']}),whole_line_rule=True,normalization_applied=False,glyph_truth_certified=False)
summary['primary_engineering_prediction_pass']=len(rows)==65 and all(g['eligible']>0 for g in summary['groups']) and all(groups[a]==groups[b] for a,b in geometry['edges']);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),new_native_data=False,text_labels_created_from_source_export_only=True,model_trained=False,views_resized=False,source_edits=False));print(summary)
