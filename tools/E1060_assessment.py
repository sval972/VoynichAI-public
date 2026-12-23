"""Mechanical support checks; explicit semantic judgments remain one observer's."""
ID='https://info.arxiv.org/help/arxiv_identifier.html'
API='https://info.arxiv.org/help/api/user-manual.html'
FLAGS=('YYMM_calendar_year_month','entry_published_initial_submission','entry_updated_last_revision')
ROLES=('SUBMISSION','ANNOUNCEMENT','ASSIGNMENT','PUBLIC_AVAILABILITY','UNSPECIFIED','MULTIPLE_AMBIGUOUS','UNASSESSED')
def check(a,source):
 assert type(a)is dict and set(a)=={'flags','identifier_event_role','usable_documentation_observed','evidence','explanation','semantic_observers'}
 assert a['semantic_observers']==1 and type(a['semantic_observers'])is int and type(a['flags'])is dict and set(a['flags'])==set(FLAGS)and all(v is None or type(v)is bool for v in a['flags'].values())
 assert a['identifier_event_role']in ROLES and type(a['usable_documentation_observed'])is bool and type(a['explanation'])is str and len(a['explanation'])<=2400
 assert type(a['evidence'])is list and len(a['evidence'])<=6
 def texts(v):
  if type(v)is str:yield v
  elif type(v)is list:
   for x in v:yield from texts(x)
  elif type(v)is dict:
   for x in v.values():yield from texts(x)
 strings=list(texts(source));quotes={ID:[],API:[]};supported=[]
 for e in a['evidence']:
  assert type(e)is dict and set(e)=={'question','URL','anchor','scope'}and e['question']in FLAGS+('identifier_event',)
  q=e['question'];url=ID if q in ['YYMM_calendar_year_month','identifier_event']else API;assert e['URL']==url
  assert type(e['anchor'])is str and 0<len(e['anchor'])<=240 and any(e['anchor']in t for t in strings)
  scope={'YYMM_calendar_year_month':'identifier','entry_published_initial_submission':'entry.published','entry_updated_last_revision':'entry.updated','identifier_event':'identifier'}[q];assert e['scope']==scope
  quotes[url].append(e['anchor']);supported.append(q)
 for k,v in a['flags'].items():
  if v is not None:assert k in supported and a['usable_documentation_observed']
 if a['identifier_event_role']!='UNASSESSED':assert 'identifier_event'in supported and a['usable_documentation_observed']
 if not a['usable_documentation_observed']:assert all(v is None for v in a['flags'].values())and a['identifier_event_role']=='UNASSESSED'and not a['evidence']
 assert all(sum(len(t.split())for t in set(values))<=25 for values in quotes.values())
 return dict(mechanical_check='PASS',semantic_independent_verification=False,semantic_observers=1,prediction_pass=None if any(v is None for v in a['flags'].values())else all(a['flags'].values()),source_event_comparison='NOT_ESTABLISHED',PDF_byte_correspondence='NOT_VERIFIED')
