from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR149_io import *
from tools.LR149_policy import tool_text,span,stop
verify();s,w=tool_text(read(B+'/00_record_return.json')['tool_result'])
labels=sorted({int(x) for x in re.findall(r'\bL([0-9]+):',s)})
assert labels==list(range(170)) and 'Total lines: 226' in s and 'STC 25744a' not in s
anchors=[]
for role,lit in [('SOURCE_TITLE','L20: # Technologies of Writing in the Age of Print'),('CURATION','The exhibition was curated by'),('WILLIS_INTRO_ONLY','John Willis’s Art of Stenographie (1602) was the first of many printed manuals'),('REPORTED_COVERAGE','Total lines: 226'),('PROVIDED_LAST_LINE','L169: At a time when Samuel Pepys')]:
 anchors.append(dict(role=role,**span(s,lit,s.index(lit))))
d=dict(utc=now(),unsupported_tool_shape=False,shared_stop=stop(s),readable=True,
 explicit_wrong_identity=False,partial_coverage=True,explicit_copy_identifier=False,
 Willis_title_author_1602=False,copy_digital_context=False,public_pointer_literal=None,
 provided_source_reference='turn91view0',original_manuscript_or_rules_read=False,
 anchors=anchors,reported_lines=226,provided_line_labels=labels,missing_reported_lines=list(range(170,226)),
 stop_without_remainder_or_retry=True,single_observer=True,
 source_role='Prior-search-exposed institutional exhibition DEVELOPMENT; partial supplied representation',
 observations=['The supplied introduction mentions Willis and1602; it does not supply the target copy description/callnumber or its own digital-image link.',
 'Many links belong to unrelated earlier exhibition items; none is assigned to the missing Willis item.',
 'Representation supplies labelled lines0–169 of226 reported; 56 reported lines absent.'],
 inferences=['The registered copy-identity and own-pointer question remains unresolved in this partial representation.'],
 unknowns=['STC25744a identity and actual source-specific digital link are not verified by this opened representation.',
 'No printed title page, complete book, sign, rules or word encoder admitted.'],
 earlier_search_claims_not_silently_promoted=True)
write(B+'/manual_record_observations.json',d);print(json.dumps(dict(partial=True,reported=226,provided=170,missing=56,copy_identifier=False,pointer=None)))
