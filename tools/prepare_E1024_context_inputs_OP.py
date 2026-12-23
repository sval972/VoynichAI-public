from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
reg=read('data/metadata/E1024_preregistration.json');entries=[]
for scope in ['E1011','E1012','E1020','E1021','E1022','E1023']:
 seal='results/'+scope+'/report_artifact_manifest.json';assert sha(seal)==reg['bindings'][seal];p='data/metadata/'+scope+'_process_outcome.json';h=read(seal)['hashes'][p];assert sha(p)==h;entries.append(dict(key=scope+'_outcome',path=p,SHA256=h,kind='AUTHORED_STATUS_METADATA'))
for scope in ['E1021','E1022','E1023']:
 seal='results/'+scope+'/report_artifact_manifest.json';assert sha(seal)==reg['bindings'][seal];p='results/'+scope+'/v1/documentary_assessment.json';h=read(seal)['hashes'][p];assert sha(p)==h;entries.append(dict(key=scope+'_assessment',path=p,SHA256=h,kind='AUTHORED_UNAVAILABLE_ASSESSMENT_NOT_SOURCE_WINDOW'))
for scope in ['E1013','E1014','E1015','E1016','E1017','E1018','E1019']:
 p='results/'+scope+'/v1/independent_audit.json';assert sha(p)==reg['bindings'][p];entries.append(dict(key=scope,path=p,SHA256=sha(p),kind='COMPLETED_AGGREGATE_METADATA_NO_SOURCE_BODY'))
for key,p in [('absence','data/metadata/E1017_original_unsupported_absences_note.json'),('extra_exposure','data/metadata/E1022_postseal_additional_exposure_note.json')]:
 assert sha(p)==reg['bindings'][p];entries.append(dict(key=key,path=p,SHA256=sha(p),kind='PRESERVATION_METADATA'))
write('data/metadata/E1024_context_inputs.json',dict(utc=now(),inputs=entries,selected_only_from_registered_bindings_or_their_frozen_seals=True,E1020_through_E1023_raw_source_windows_NOT_DECODED=True,no_new_source_reading=True));print('E1024 context metadata selected/pinned through registered parent seals; source windows not decoded.')
