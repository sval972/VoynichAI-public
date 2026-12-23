import json,re,hashlib
from pathlib import Path
def resolve(raw,path,expected):
 value=json.loads(raw)
 if type(path)is not list:raise ValueError('selector path')
 for part in path:
  if type(value)is list:
   if type(part)is not int or not 0<=part<len(value):raise ValueError('list selector')
  elif type(value)is dict:
   if type(part)is not str or part not in value:raise ValueError('object selector')
  else:raise ValueError('selector container')
  value=value[part]
 if type(value)is not int or type(expected)is not int or value!=expected:raise ValueError('exact strict integer claim')
 return value
def render(template,claims):
 labels=[c['label']for c in claims];ids=[c['id']for c in claims]
 if len(labels)!=len(set(labels))or len(ids)!=len(set(ids))or set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',template))!=set(labels):raise ValueError('claim placeholders/IDs')
 for c in claims:template=template.replace('{{'+c['label']+'}}',format(c['value'],',')+' ('+c['id']+')')
 if '{{'in template or '}}'in template:raise ValueError('unresolved placeholder')
 return template
def qualify():
 assert resolve(b'{"a":[7]}',['a',0],7)==7
 bad=0
 for raw,path,expected in [(b'{"a":true}',['a'],1),(b'{"a":7}',['a'],True),(b'{}',['a'],1),(b'{"a":[7]}',['a',True],7),(b'{"a":7}',['a','x'],7),(b'{"a":8}',['a'],7)]:
  try:resolve(raw,path,expected)
  except(ValueError,KeyError):bad+=1
  else:raise AssertionError('claim refusal')
 claims=[dict(label='A',id='C1',value=1234)];assert render('{{A}}',claims)=='1,234 (C1)'
 for template,rows in [('{{OTHER}}',claims),('{{A}}',claims+claims),('{{A}} {{broken}}',claims)]:
  try:render(template,rows)
  except ValueError:pass
  else:raise AssertionError('format refusal')
 return dict(status='PASS',strict_selector_refusals=bad,duplicate_ids_unknown_or_unresolved_placeholders_refused=True,owned_only=True)
