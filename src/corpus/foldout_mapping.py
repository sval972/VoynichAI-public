"""E034 source-linked composite mapping guards; no visual inference."""
ALIASES={'f101v1':'f101v'}
def surface_groups(surfaces,split):
 result={}
 for surface in surfaces:
  canonical=ALIASES.get(surface,surface);found=[g for g,v in split.items() if canonical in v['pages']]
  if len(found)!=1:raise ValueError('Unknown/ambiguous physical surface: '+surface)
  group=found[0]
  if split[group]['split']!='train':raise ValueError('Nontraining surface: '+surface)
  result[surface]=dict(canonical_page=canonical,folio_group=group,split='train')
 return result

def validate_box(box,outer):
 if len(box)!=4 or any(type(x) is not int for x in box):raise ValueError('Integer rectangle required')
 x0,y0,x1,y1=box;a,b,c,d=outer
 if not(a<=x0<x1<=c and b<=y0<y1<=d):raise ValueError('Rectangle outside permitted envelope')
 return True

def canvas_by_id(canvases,oid):
 matches=[c for c in canvases if c['canvas_id'].endswith('/'+oid)]
 if len(matches)!=1:raise ValueError('Canvas ID not unique')
 return matches[0]
