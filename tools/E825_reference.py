"""Separate exact-premise gate, reachability and source-relation check."""
import itertools
def source(b):
 required=[(29,'RULE_COMPOSITION_CONSTRAINT','For a small Particle, as it is the subiect whereunto another small Particle is affixed, hath the respect of a great Character, being compared vnto it:'),(30,'SOURCE_INTEGRAL_DEFINITION','An Integrall, is a note expressing by particles all the needfull letters of a word; and the first letter by a great Particle.'),(32,'RULE_COMPOSITION_CONSTRAINT','as in the word Armes, r is affixed to a in the Aphthonge place thereof: m is affixed to r in Aphthonge place of r: and s to m in the Aphthonge place of m:')]
 for number,kind,text in required:
  o=b['page'+str(number)]
  if type(o.get('PDF_page')) is not int or o['PDF_page']!=number or o.get('view_status')!='COMPLETE':raise ValueError('source identity')
  matches=[r for r in o['visible_literals'] if r.get('role')==kind]
  if matches!=[{'text':text,'role':kind,'confidence':'HIGH'}]:raise ValueError('premise mismatch')
 return {'r':'a','m':'r','s':'m'}

def graph(ps):
 labels=['a','r','m','s'];edges=[]
 for child in range(1,4):edges.append({'parent':ps[child-1],'child':child,'slot':'APHTHONGE'})
 nodes=[{'id':i,'source_label':v,'word_role':('GREAT' if not i else 'SMALL'),'is_local_carrier':i in ps} for i,v in enumerate(labels)]
 return {'word_literal':'Armes','nodes':nodes,'edges':edges}

def tree(g):
 try:
  if not isinstance(g,dict) or sorted(g)!=['edges','nodes','word_literal'] or g['word_literal']!='Armes' or type(g['nodes'])!=list or len(g['nodes'])!=4 or type(g['edges'])!=list or len(g['edges'])!=3:return False
  parents=[];children=[];adj={i:[] for i in range(4)}
  for e in g['edges']:
   if type(e)!=dict or set(e)!={'child','parent','slot'} or any(type(e[k]) is not int for k in ['parent','child']) or e['parent']<0 or e['parent']>3 or e['child']<1 or e['child']>3 or e['slot']!='APHTHONGE' or e['parent']==e['child']:return False
   parents.append(e['parent']);children.append(e['child']);adj[e['parent']].append(e['child'])
  if sorted(children)!=[1,2,3]:return False
  for index,n in enumerate(g['nodes']):
   if type(n)!=dict or set(n)!={'id','source_label','word_role','is_local_carrier'} or type(n['id']) is not int or n['id']!=index or n['source_label']!=['a','r','m','s'][index] or n['word_role']!=('GREAT' if index==0 else 'SMALL') or type(n['is_local_carrier']) is not bool or n['is_local_carrier']!=(index in parents):return False
  reached={0};pending=[0]
  while pending:
   at=pending.pop()
   for child in adj[at]:
    if child in reached:return False
    reached.add(child);pending.append(child)
  return len(reached)==4
 except (KeyError,IndexError,TypeError):return False

def expected(b):
 relation=source(b);labels=['a','r','m','s'];ps=[labels.index(relation[child]) for child in labels[1:]];truth=graph(ps);star=graph([0,0,0]);records=[]
 for assignment in itertools.product(range(4),repeat=3):
  if any(parent==child for child,parent in enumerate(assignment,1)):continue
  g=graph(assignment);ok=tree(g);records.append({'parents':list(assignment),'valid_rooted_tree':ok,'matches_source':ok and all(assignment[i]==ps[i] for i in range(3))})
 mismatches=[]
 for c in range(1,4):
  if ps[c-1]!=0:mismatches.append({'child':c,'source_parent':ps[c-1],'alternative_parent':0})
 return {'source_graph':truth,'root_star_alternative':star,'parent_mismatches':mismatches,'flattened_ordered_labels':labels,'parent_erasure_equal':True,'parent_assignment_checks':records,'assignment_count':27,'valid_tree_count':sum(r['valid_rooted_tree'] for r in records),'invalid_graph_count':sum(not r['valid_rooted_tree'] for r in records),'source_matching_count':sum(r['matches_source'] for r in records),'scope':'ONE_SUPPLIED_SOURCE_GRAPH_NOT_PHYSICAL_OR_NATIVE'}

def strict(a,b):
 if type(a)!=type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(strict(a[k],b[k]) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(strict(x,y) for x,y in zip(a,b))
 return a==b
def check(v,b):
 try:return strict(v,expected(b))
 except (KeyError,ValueError,TypeError,IndexError):return False
