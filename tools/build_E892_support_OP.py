from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E890_io as prior
names=['E890_io.py','E890_layout.py','E890_layout_reference.py','E890_patterns.py','E890_producer.py','E890_reference.py','E890_fixtures.py','E890_verify.py','E890_reader.py','E890_worker.py','E890_preflight.py','run_E890.py','run_E890_final.py','issue_E890_launch_permit.py','prepare_E890_reading.py','record_E890_reading.py','qualify_E890.py','audit_E890.py','freeze_E890.py']
for old in names:
 new=old.replace('E890','E892');s=(R/'tools'/old).read_text(encoding='utf8').replace('E890','E892')
 if new in ['E892_producer.py','E892_reference.py']:
  s=s.replace('def execute(reg,headings,font,Image,ImageDraw,np,torch,transform,out):','def execute(reg,headings,font,Image,ImageDraw,np,torch,transform,out,progress):')
  if new=='E892_producer.py':
   s=s.replace('from tools import E892_layout as layout','from tools import E892_layout as layout\nfrom tools.E892_enum import normalize,scalar_attributes');s=s.replace("int(ts[0].interpolation)==3", "normalize(ts[0].interpolation)['value']=='bicubic'");s=s.replace(" return dict(stages=names", " scalar_attributes(ts[0],ts[1],ts[4])\n return dict(stages=names");s=s.replace('interpolation=int(ts[0].interpolation)','interpolation=normalize(ts[0].interpolation)[\'value\'],interpolation_enum=normalize(ts[0].interpolation)');s=s.replace(' layouts=[layout.compile',"  progress['completed_synthetic_cases']=len(records)\n layouts=[layout.compile");s=s.replace(";synthetic=layout.compile", ";progress['completed_heading_layouts']=len(layouts);synthetic=layout.compile");s=s.replace('canvas.save(path);ink=',"canvas.save(path);progress['synthetic_raster_saved']=True;ink=")
  else:
   s=s.replace('from tools import E892_layout_reference as layout','from tools import E892_layout_reference as layout\nfrom tools.E892_enum_reference import normalize,scalar_attributes');s=s.replace('a.interpolation.value==3',"normalize(a.interpolation)['value']=='bicubic'");s=s.replace(" return {'stages':labels", " scalar_attributes(a,b,e)\n return {'stages':labels");s=s.replace("'interpolation':a.interpolation.value", "'interpolation':normalize(a.interpolation)['value'],'interpolation_enum':normalize(a.interpolation)");s=s.replace(' heading_rows=[layout.compile',"  progress['completed_synthetic_cases']=len(rows)\n heading_rows=[layout.compile");s=s.replace(";synthetic=layout.compile", ";progress['completed_heading_layouts']=len(heading_rows);synthetic=layout.compile");s=s.replace('canvas.save(path);bbox=',"canvas.save(path);progress['synthetic_raster_saved']=True;bbox=")
 if new=='E892_reader.py':
  s=s.replace("  if p is not None:","  if row is not None:\n   value=row['value'];v.setdefault('progress',[]).append(dict(role=mode,progress=value.get('progress'),recipe_observation=value.get('recipe_observation'),diagnostic=None if value.get('diagnostic')is None else {k:value['diagnostic'][k] for k in ['type','stage','code']}))\n  if p is not None:")
 if new=='E892_fixtures.py':s=s.replace("v.update(probe=probe,diagnostic=None", "v.update(recipe_observation=probe['recipe'],progress=dict(completed_synthetic_cases=1,completed_heading_layouts=4,synthetic_raster_saved=True),probe=probe,diagnostic=None")
 if new=='E892_verify.py':s=s.replace("fields=['recipe'", "fields=['recipe'")
 if new=='freeze_E892.py':
  s=s.replace("tags=['E892_registration_v1','OP_E892_support_v1','E892_qualification_v1']", "enum=io.read(io.BASE+'/qualification_enum.json');assert enum['status']=='PASS' and enum['actual_target_imports_or_font_parses']==0\ntags=['E892_registration_v1','OP_E892_support_v1','E892_qualification_v1','E892_enum_qualification_v1']")
  s=s.replace("qualification_case_count=q['case_count']", "qualification_case_count=q['case_count'],enum_case_count=enum['case_count'],E890_originals_unchanged=True")
 ast.parse(s);(R/'tools'/new).open('x',encoding='utf8').write(s)
print('E892 scope support copied with prospective Enum-only correction and explicit progress retention; E890 unchanged')
