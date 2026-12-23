import re
from tools.E844_io import decode

def resolve(raw,spec):
 value=decode(raw);path=spec['path'];expected=spec['expected'];assert type(path)is list and path and type(expected)is int
 for key in path:
  if type(value)is dict:
   if type(key)is not str or key in ['.','..']or key not in value:raise ValueError('object selector')
  elif type(value)is list:
   if type(key)is not int or not 0<=key<len(value):raise ValueError('array selector')
  else:raise ValueError('container')
  value=value[key]
 op=spec['operation']
 if op=='value':result=value
 elif op=='length':
  if type(value)is not list:raise ValueError('list length only')
  result=len(value)
 elif op=='count_true':
  if type(value)is not list or type(spec.get('field'))is not str:raise ValueError('boolean tally')
  result=0
  for row in value:
   if type(row)is not dict or spec['field']not in row or type(row[spec['field']])is not bool:raise ValueError('exact bool only')
   result+=int(row[spec['field']])
 else:raise ValueError('unknown operation')
 if type(result)is not int or result!=expected:raise ValueError('strict known integer')
 return result

def render(template,claims):
 labels=[c['label']for c in claims];ids=[c['id']for c in claims];assert len(set(labels))==len(labels)and len(set(ids))==len(ids)and set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',template))==set(labels)
 for c in claims:template=template.replace('{{'+c['label']+'}}',format(c['value'],',')+' ('+c['id']+')')
 assert '{{'not in template and '}}'not in template;return template
