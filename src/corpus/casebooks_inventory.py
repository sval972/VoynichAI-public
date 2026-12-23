"""Source-only Casebooks inventory with conservative translation and folio auditing."""
import hashlib,re
from collections import Counter
from src.corpus.structured_tei import parse,Node,TEI
X='http://www.w3.org/XML/1998/namespace|id'
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def folio_group(primary_ids,loci):
 reasons=[]
 if len(primary_ids)!=1 or not primary_ids[0].get('n'):reasons.append('primary_manuscript_id_not_unique')
 if len(loci)!=1:reasons.append('locus_not_unique')
 else:
  a=loci[0].get('from');b=loci[0].get('to')
  if not a or a!=b:reasons.append('missing_or_multiside_locus')
  elif not re.fullmatch(r'[0-9]{4}[A-Z]?[rv]',a):reasons.append('not_supported_folio_label')
 return {'key':None if reasons else primary_ids[0]['n']+'|'+loci[0]['from'][:-1],'manuscript':None if reasons else primary_ids[0]['n'],'reasons':reasons}
def inventory(raw,dtd):
 root,meta=parse(raw,{'../schema/entities.dtd':dtd});nodes=[root,*root.elements()];parents={};ids={n.attrs[X]:n for n in nodes if X in n.attrs}
 for n in nodes:
  for c in n.children:
   if isinstance(c,Node):parents[c.path]=n
 bodies=[n for n in nodes if n.tag==TEI+'|body'];assert len(bodies)==1,'Expected exactly one body';body=bodies[0];bn=[body,*body.elements()];bodypaths={n.path for n in bn};divs=[n for n in bn if n.tag==TEI+'|div'];divids={n.attrs[X]:n for n in divs if X in n.attrs};headerids={n.attrs[X] for n in nodes if X in n.attrs and n.path not in bodypaths};issues=[];links=[];linkedtrans=set();linkedorg=set()
 for n in bn:
  if n.tag==TEI+'|link' and n.attrs.get('type')=='is-translation-of':
   targets=n.attrs.get('target','').split();valid=len(targets)==2 and len(set(targets))==2 and all(t.startswith('#') and t[1:] in divids for t in targets)
   links.append({'path':n.path,'attrs':n.attrs,'targets':targets,'valid':valid})
   if valid:linkedorg.add(targets[0][1:]);linkedtrans.add(targets[1][1:])
   else:issues.append('invalid_translation_link:'+n.path)
 declared=set();divisionrows=[]
 for n in divs:
  ident=n.attrs.get(X);decls=n.attrs.get('decls','').split();bydecl='#translation' in decls and 'translation' in headerids
  if '#translation' in decls and not bydecl:issues.append('unresolved_translation_declaration:'+n.path)
  if bydecl:declared.add(n.path)
  bylink=ident in linkedtrans;is_trans=bydecl or bylink
  if ident in linkedorg and is_trans:issues.append('contradictory_original_translation:'+n.path)
  if bydecl and ident and ident not in linkedtrans:issues.append('declared_translation_without_link:'+n.path)
  # A linked translation lacking decls is recorded as evidence difference, not contradiction.
  if any(parents.get(n.path) is d or n.path.startswith(d.path+'/') for d in divs if d is not n):nested=True
  else:nested=False
  divisionrows.append({'path':n.path,'attrs':n.attrs,'text_sha256_all_branches':digest(n.text()),'text_codepoints_all_branches':len(n.text()),'translation_by_declaration':bydecl,'translation_by_link':bylink,'translation':is_trans,'nested_division':nested})
 transpaths=[n['path'] for n in divisionrows if n['translation']]
 def intrans(n):return any(n.path==p or n.path.startswith(p+'/') for p in transpaths)
 choices=[]
 for n in bn:
  if n.tag==TEI+'|choice':
   children=[c for c in n.children if isinstance(c,Node)];choices.append({'path':n.path,'attrs':n.attrs,'in_translation':intrans(n),'branches':[{'tag':c.tag,'attrs':c.attrs,'path':c.path,'text_sha256':digest(c.text()),'codepoints':len(c.text()),'descendant_tags':dict(sorted(Counter(v.tag for v in c.elements()).items()))} for c in children],'direct_nonwhitespace_text':any(isinstance(c,str) and c.strip() for c in n.children)})
 def small(n):return {'path':n.path,'attrs':n.attrs,'text':n.text()}
 fields={name:[small(n) for n in nodes if n.tag==TEI+'|'+name] for name in ['idno','locus','language','handNote','samplingDecl','graphic']}
 primary=[n.attrs for n in nodes if n.tag==TEI+'|idno' and parents.get(n.path) is not None and parents[n.path].tag==TEI+'|msIdentifier'];loci=[n.attrs for n in nodes if n.tag==TEI+'|locus'];group=folio_group(primary,loci)
 glyphs=[{'path':n.path,'attrs':n.attrs,'text_sha256':digest(n.text()),'codepoints':len(n.text()),'reference_resolves':n.attrs.get('ref','').startswith('#') and n.attrs['ref'][1:] in ids,'in_translation':intrans(n)} for n in bn if n.tag==TEI+'|g']
 return {'schema_counts':meta['element_counts'],'body_element_counts':dict(sorted(Counter(n.tag for n in bn).items())),'body_attribute_counts':dict(sorted(Counter(n.tag+' @'+k for n in bn for k in n.attrs).items())),'ids':meta['xml_ids'],'external_reads':meta['external_reads'],'comments':[{'text_sha256':digest(x['text']),'codepoints':len(x['text'])} for x in meta['comments']],'fields':fields,'primary_ids':primary,'group':group,'divisions':divisionrows,'translation_links':links,'translation_issues':sorted(set(issues)),'choices':choices,'glyphs':glyphs,'char_declarations':[{'path':n.path,'attrs':n.attrs,'text_sha256':digest(n.text()),'codepoints':len(n.text())} for n in nodes if n.tag in [TEI+'|char',TEI+'|glyph']],'interventions':{tag:{'all_body':sum(n.tag==TEI+'|'+tag for n in bn),'outside_translation':sum(n.tag==TEI+'|'+tag and not intrans(n) for n in bn)} for tag in ['gap','supplied','unclear','add','del','sic','corr','subst','note']},'raw_replacement_characters':raw.decode('utf-8').count('\ufffd'),'body_replacement_characters':body.text().count('\ufffd'),'body_text_sha256_all_branches':digest(body.text()),'reading_extracted':False}
