import hashlib
from tools.E985_notes_B import check
def finish(value,status,window,has_notes,load_notes=None):
 if type(has_notes)!=bool or status not in ('COMPLETE','PARTIAL','TRUNCATED','NOT_STARTED'):raise ValueError('receipt')
 if value['P0']!='PASS_SCOPED_PROVENANCE'or status in ('PARTIAL','TRUNCATED','NOT_STARTED'):
  if has_notes:raise ValueError('partial notes')
  return {'status':'PRESERVE_ORIGINAL_PARTIAL','note_audit':None,'manual_support':None}
 projection=value['projection']
 if projection is None:
  if has_notes or window is not None:raise ValueError('unadmitted window')
  return {'status':'COMPLETE_TECHNICAL_NO_REVIEW_WINDOW','note_audit':None,'manual_support':None}
 if projection['prediction_pass']is False:
  if has_notes or window is not None:raise ValueError('no locator notes')
  return {'status':'COMPLETE_TECHNICAL_NO_REVIEW_WINDOW','note_audit':None,'manual_support':None}
 if projection['prediction_pass']is not True or type(window)!=str or len(window)<1 or len(window)>4096:raise ValueError('window')
 if hashlib.sha256(window.encode('utf8')).hexdigest()!=projection['fixed_window']['window_UTF8_SHA256']or has_notes is not True or not callable(load_notes):raise ValueError('window identity/notes')
 result=check(window,load_notes());return {'status':'COMPLETE_DOCUMENTARY_WINDOW','note_audit':result,'manual_support':result['manual_source_support_verdicts']}
