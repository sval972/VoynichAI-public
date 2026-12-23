from pathlib import Path
import sys,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E484_manifest_leaf import select_leaf
p=load('data/metadata/LR074_preregistration.json');verify_bindings(p['bindings']);out=Path('results/LR074/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E484_manifest_leaf'));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==6
a=load('data/raw/E484_Indic_manifests/case1.json');b=load('literature/raw/LR065/object_1_manifest.body');rows=[]
for label in ['1r','1v']:
    old=select_leaf(a,label);new=select_leaf(b,label);rows.append(dict(label=label,old=old,new=new,canvas_identity_equal=old['canvas_id']==new['canvas_id'],ordinal_equal=old['canvas_ordinal']==new['canvas_ordinal'],dimensions_equal=old['canvas_dimensions']==new['canvas_dimensions'] and old['image_dimensions']==new['image_dimensions']))
def scalar(x):
    if isinstance(x,str):return x
    vals=[s for v in x.values() for s in v];assert len(vals)==1;return vals[0]
fields=[]
for field in p['metadata_fields']:
    old=[m['value'] for m in a['metadata'] if m['label']==field];new=[scalar(m['value']) for m in b['metadata'] if scalar(m['label'])==field];assert len(old)==len(new)==1;fields.append(dict(field=field,old_literal=old[0],new_literal=new[0],equal=old==new))
earlier=load('data/metadata/E488_preregistration.json')['selection'];later=load('data/metadata/E593_preregistration.json')['sources'][1]['canvas'];earlier_match=earlier['canvas_id']==rows[1]['old']['canvas_id'];later_match=later['id']==rows[0]['new']['canvas_id'];same=a['@id']==b['id'] and all(all(row[k] for k in ['canvas_identity_equal','ordinal_equal','dimensions_equal']) for row in rows) and all(f['equal'] for f in fields) and earlier_match and later_match
dump(out/'leaf_crosswalk.json',dict(status='RECONCILED' if same else 'UNKNOWN_DO_NOT_MERGE',retrospective=True,old_manifest_id=a['@id'],new_manifest_id=b['id'],rows=rows,metadata=fields,E488_exact_1v_selection_matches=earlier_match,E593_exact_1r_selection_matches=later_match,observation_source='results/E488/v1/observer_record.json',coarse_writing_reference_retained=same,E593_closed_gate_unchanged=True,no_new_image_or_pixel_identity_claim=True,new_image_requests=0,new_views=0,native_H012_test=False,fixtures=6))
