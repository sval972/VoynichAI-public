from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
for role in ['A','B']:
 old=(R/('tools/E1034_assessment_'+role+'.py')).read_text();s=old.replace('positional_point_channels','collection_identity').replace('pen_contact_boundary_semantics','coordinate_convention').replace('explicit_file_format','recording_omission').replace('EXPLICIT_POINT_CONTACT_FORMAT_ASSERTIONS_VISIBLE','EXPLICIT_COMPANION_ASSERTIONS_VISIBLE').replace('POINT_CONTACT_FORMAT_NOT_ESTABLISHED_IN_RETURN','COMPANION_ASSERTIONS_NOT_ESTABLISHED_IN_VIEW').replace('source_assertions_only_not_verified_annotation_or_physical_truth','source_assertions_only_not_verified_acquisition_or_calibration')
 if role=='A':s=s.replace("available=a['documentary_window_available'];p=projection","available=a['documentary_window_available'];p=None if projection is None or projection['status']!='COMPLETE'else dict(window=projection['source_text'],explicit_tool_or_service_error=False)")
 else:s=s.replace('def assess(p,a):','def assess(p,a):\n p=None if p is None or p[\'status\']!=\'COMPLETE\'else dict(window=p[\'source_text\'],explicit_tool_or_service_error=False)')
 ast.parse(s);(R/('tools/E1047_assessment_'+role+'.py')).open('x',encoding='utf8',newline='\n').write(s)
print('E1047 strict formal assertion validators prepared; no source decoding/view or semantic assessment.')
