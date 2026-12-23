"""Pure closure classifier; no report/index mutation or source acquisition."""
from tools.E972_reference import project
def checked_projection(a,raw,call):
 try:p=project(raw,call)
 except(ValueError,TypeError,KeyError,UnicodeError,OverflowError):p=None
 assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['projection']==p
 want='NOT_READY_CONTRACT'if p is None else'SOURCE_TOOL_EXCEPTION'if p['tool_raised']else'CANDIDATE_LITERAL_URL_ONLY'if p['selected_URL']else'NO_CANDIDATE_IN_REGISTERED_WINDOW';assert a['P1']==want and a['prediction_pass']is(p['prediction_pass']if p else None)
 if p is not None:return p
 return dict(representation=None,full_representation_scalars=None,serialized_return_bytes=None,window_scalars=0,unread_remainder_scalars=None,full_representation_UTF8_SHA256=None,window_UTF8_SHA256=None,unread_remainder_UTF8_SHA256=None,literal_occurrences=[],unique_candidate_URLs=[],selected_URL=None,prediction_pass=None,tool_raised=raw.get('tool_raised'),source_projection_unavailable=True)
