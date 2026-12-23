from pathlib import Path
import sys,re,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR151_io import *
from tools.LR151_policy import tool_text,span,stop,observation
verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);assert type(s) is str
assert 'Total lines: 466' in s and s.rstrip().endswith('data/voynich-units/morphometry_voynichese/voynichese_boxes/f86v5.js')
assert len(s)==23999 and re.findall(r'\[v[0-9]+\]',s)==['[v1]']
author_start=s.index('Authors:');author_end=s.index('\n',author_start);author=s[author_start:author_end]
h0=s.index('## Submission history');h1=s.index('Full-text links:',h0);history=s[h0:h1]
line='[v1] Mon, 17 Aug 2026 20:05:12 UTC (6,897 KB)';assert line in history
anchors=[]
for role,lit,at in [('ID','[2608.17096]',s.index('[2608.17096]')),('AUTHORS',author,author_start),('HISTORY',history,h0)]:anchors.append(dict(role=role,**span(s,lit,at)))
d=dict(utc=now(),readable=True,shared_stop=stop(s),explicit_wrong_identity=False,partial_coverage=True,metadata_identity=True,history_complete=True,original_body_or_code_read=False,anchors=anchors,versions=[dict(number=1,date_literal='Mon, 17 Aug 2026 20:05:12 UTC',line_anchor=span(s,line,s.index(line)))],wrapper=w,tool_return_characters=len(s),represented_total_lines=466,represented_last_line=283,no_retry=True,observations=['Known paper title and author surnames appear in its record; visible submission-history section contains v1only and is bounded by the following full-text-links heading.','Managed return ends at L283although header declares466lines; whole-record coverage is PARTIAL. No second open/find/click or alternative client is used.','An ancillary filename list and abstract aggregates were incidental metadata. No linked file, paper body, archive, code, image or corpus was opened.'],limitations=['A visible v1entry is not certification of complete live currency. Frozen partial-coverage gate remains UNKNOWN/VERSION_NOT_CONFIRMED.','Cached managed representation, one observer, no independent bibliography or scientific replication.'],incidental_public_abstract_claims_quarantined=True,ancillary_filenames_metadata_only_not_file_values=True,metadata_scope_closed=True)
d['gates']=observation(s,d);assert d['gates']==dict(P1='UNKNOWN',P2='VERSION_NOT_CONFIRMED',P3='NO_NEW_SOURCE_OR_RULES_ADMITTED')
write(B+'/observations.json',d);print(json.dumps(dict(gates=d['gates'],represented_versions=[1],whole_coverage_partial=True,no_retry=True)))
