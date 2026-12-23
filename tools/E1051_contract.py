import re
from tools.E1000_frame_A import parse
def resolve(raw,path,expected):
 value=parse(raw)
 if type(path)is not list or not path or type(expected)is not int:raise ValueError('claim selector/expected')
 for key in path:
  if type(value)is dict:
   if type(key)is not str or key in ['.','..'] or key not in value:raise ValueError('object path')
  elif type(value)is list:
   if type(key)is not int or not 0<=key<len(value):raise ValueError('list path')
  else:raise ValueError('scalar container')
  value=value[key]
 if type(value)is not int or value!=expected:raise ValueError('strict integer claim')
 return value
def render(template,claims):
 labels=[c['label'] for c in claims];ids=[c['id'] for c in claims]
 if len(set(labels))!=len(labels) or len(set(ids))!=len(ids) or set(re.findall(r'\{\{([A-Z0-9_]+)\}\}',template))!=set(labels):raise ValueError('placeholders/IDs')
 for c in claims:template=template.replace('{{'+c['label']+'}}',format(c['value'],',')+' ('+c['id']+')')
 if '{{' in template or '}}' in template:raise ValueError('unresolved')
 return template
