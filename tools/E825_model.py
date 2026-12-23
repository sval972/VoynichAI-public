"""One source-supplied local-carrier graph, never image coordinates."""
import itertools,re
PREMISES={
29:('RULE_COMPOSITION_CONSTRAINT','For a small Particle, as it is the subiect whereunto another small Particle is affixed, hath the respect of a great Character, being compared vnto it:'),
30:('SOURCE_INTEGRAL_DEFINITION','An Integrall, is a note expressing by particles all the needfull letters of a word; and the first letter by a great Particle.'),
32:('RULE_COMPOSITION_CONSTRAINT','as in the word Armes, r is affixed to a in the Aphthonge place thereof: m is affixed to r in Aphthonge place of r: and s to m in the Aphthonge place of m:')}

def premises(b):
 for page,(role,text) in PREMISES.items():
  o=b['page'+str(page)]
  if type(o.get('PDF_page'))!=int or o['PDF_page']!=page or o.get('view_status')!='COMPLETE':raise ValueError('complete source page')
  rows=[x for x in o['visible_literals'] if x.get('role')==role]
  if len(rows)!=1 or rows[0].get('confidence')!='HIGH' or rows[0].get('text')!=text:raise ValueError('exact unique HIGH premise')
 return PREMISES[32][1]

def graph(parents):
 edges=[dict(parent=parent,child=i+1,slot='APHTHONGE') for i,parent in enumerate(parents)]
 nodes=[dict(id=i,source_label=v,word_role='GREAT' if i==0 else 'SMALL',is_local_carrier=any(e['parent']==i for e in edges)) for i,v in enumerate(['a','r','m','s'])]
 return dict(word_literal='Armes',nodes=nodes,edges=edges)

def tree(g):
 try:
  if type(g)!=dict or set(g)!={'word_literal','nodes','edges'} or g['word_literal']!='Armes' or type(g['nodes'])!=list or len(g['nodes'])!=4 or type(g['edges'])!=list or len(g['edges'])!=3:return False
  for i,n in enumerate(g['nodes']):
   if type(n)!=dict or set(n)!={'id','source_label','word_role','is_local_carrier'} or type(n['id'])!=int or n['id']!=i or n['source_label']!=['a','r','m','s'][i] or n['word_role']!=('GREAT' if i==0 else 'SMALL') or type(n['is_local_carrier'])!=bool:return False
  parent={}
  for e in g['edges']:
   if type(e)!=dict or set(e)!={'parent','child','slot'} or type(e['parent'])!=int or type(e['child'])!=int or e['parent'] not in range(4) or e['child'] not in [1,2,3] or e['parent']==e['child'] or e['child'] in parent or e['slot']!='APHTHONGE':return False
   parent[e['child']]=e['parent']
  if set(parent)!={1,2,3}:return False
  for i in [1,2,3]:
   seen=set();at=i
   while at!=0:
    if at in seen:return False
    seen.add(at);at=parent[at]
  return all(n['is_local_carrier']==any(e['parent']==n['id'] for e in g['edges']) for n in g['nodes'])
 except (KeyError,TypeError,IndexError):return False

def output(b):
 text=premises(b);labels=['a','r','m','s'];parents=[]
 for child,pattern in [('r',r'r is affixed to ([a-z])'),('m',r'm is affixed to ([a-z])'),('s',r's to ([a-z])')]:parents.append(labels.index(re.search(pattern,text)[1]))
 source=graph(parents);assert tree(source);alternative=graph([0,0,0]);cases=[]
 for ps in itertools.product(*[[j for j in range(4) if j!=i] for i in [1,2,3]]):
  g=graph(ps);valid=tree(g);cases.append(dict(parents=list(ps),valid_rooted_tree=valid,matches_source=valid and g==source))
 differences=[dict(child=a['child'],source_parent=a['parent'],alternative_parent=z['parent']) for a,z in zip(source['edges'],alternative['edges']) if a['parent']!=z['parent']]
 return dict(source_graph=source,root_star_alternative=alternative,parent_mismatches=differences,flattened_ordered_labels=labels,parent_erasure_equal=[n['source_label'] for n in source['nodes']]==[n['source_label'] for n in alternative['nodes']],parent_assignment_checks=cases,assignment_count=len(cases),valid_tree_count=sum(x['valid_rooted_tree'] for x in cases),invalid_graph_count=sum(not x['valid_rooted_tree'] for x in cases),source_matching_count=sum(x['matches_source'] for x in cases),scope='ONE_SUPPLIED_SOURCE_GRAPH_NOT_PHYSICAL_OR_NATIVE')
