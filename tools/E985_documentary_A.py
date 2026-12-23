import hashlib
from tools.E985_notes_A import check
def finish(a,reading_status,text,notes_present,load_notes=None):
 if type(notes_present)is not bool or reading_status not in ['COMPLETE','PARTIAL','TRUNCATED','NOT_STARTED']:raise ValueError('closure descriptor')
 if a['P0']!='PASS_SCOPED_PROVENANCE'or reading_status!='COMPLETE':
  if notes_present:raise ValueError('notes on partial')
  return dict(status='PRESERVE_ORIGINAL_PARTIAL',note_audit=None,manual_support=None)
 p=a['projection']
 if p is None or p['prediction_pass']is False:
  if notes_present or text is not None:raise ValueError('notes/text without admitted window')
  return dict(status='COMPLETE_TECHNICAL_NO_REVIEW_WINDOW',note_audit=None,manual_support=None)
 if p['prediction_pass']is not True or type(text)is not str or not text or len(text)>4096 or hashlib.sha256(text.encode()).hexdigest()!=p['fixed_window']['window_UTF8_SHA256']or not notes_present or not callable(load_notes):raise ValueError('required window/notes')
 audit=check(text,load_notes());return dict(status='COMPLETE_DOCUMENTARY_WINDOW',note_audit=audit,manual_support=audit['manual_source_support_verdicts'])
