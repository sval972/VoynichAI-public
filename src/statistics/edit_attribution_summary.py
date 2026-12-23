"""Exact-rational aggregation of registered E195 optimal-edit events."""
from fractions import Fraction

def fraction_record(x):return dict(numerator=x.numerator,denominator=x.denominator)
def summarize_attributions(records):
 groups={};classes={};positions={};pairs={}
 for r in records:
  group=(r['arm'],r['mode'],r['role'],r['subset']);g=groups.setdefault(group,dict(lines=0,reference_labels=0,predicted_labels=0,edit_errors=0,ambiguous_alignments=0,operation_expectations={k:Fraction(0) for k in ('match','substitute','delete','insert')}));a=r['attribution'];g['lines']+=1;g['reference_labels']+=len(a['reference']);g['predicted_labels']+=len(a['predicted']);g['edit_errors']+=a['edit_distance'];g['ambiguous_alignments']+=a['optimal_alignment_paths']>1
  for cid in range(32):
   key=group+(cid,);c=classes.setdefault(key,dict(reference_support=0,predicted_support=0,match=Fraction(0),substitute_out=Fraction(0),substitute_in=Fraction(0),delete=Fraction(0),insert=Fraction(0)));c['reference_support']+=a['reference'].count(cid);c['predicted_support']+=a['predicted'].count(cid)
  for i,cid in enumerate(a['reference']):
   position='singleton' if len(a['reference'])==1 else 'first' if i==0 else 'last' if i==len(a['reference'])-1 else 'interior';p=positions.setdefault(group+(position,cid),dict(reference_support=0,match=Fraction(0),substitute=Fraction(0),delete=Fraction(0)));p['reference_support']+=1
  for e in a['events']:
   w=Fraction(e['path_numerator'],e['path_denominator']);op=e['operation'];g['operation_expectations'][op]+=w;ref=e['reference_label'];pred=e['predicted_label']
   if ref is not None:
    k='substitute_out' if op=='substitute' else op;classes[group+(ref,)][k]+=w;i=e['reference_index'];position='singleton' if len(a['reference'])==1 else 'first' if i==0 else 'last' if i==len(a['reference'])-1 else 'interior';positions[group+(position,ref)][op]+=w
   if pred is not None and op in ('substitute','insert'):classes[group+(pred,)]['substitute_in' if op=='substitute' else op]+=w
   if op=='substitute':key=group+(ref,pred);pairs[key]=pairs.get(key,Fraction(0))+w
 for g in groups.values():
  q=g['operation_expectations'];assert q['substitute']+q['delete']+q['insert']==g['edit_errors'];assert q['match']+q['substitute']+q['delete']==g['reference_labels'];assert q['match']+q['substitute']+q['insert']==g['predicted_labels']
 def wrap(d):
  output=[]
  for key,value in sorted(d.items()):
   fields=dict(arm=key[0],mode=key[1],role=key[2],subset=key[3])
   if d is classes:fields['class_id']=key[4]
   if d is positions:fields.update(position=key[4],class_id=key[5])
   if d is pairs:fields.update(reference_class_id=key[4],predicted_class_id=key[5]);value=dict(expected_substitutions=value)
   v={}
   for k,x in value.items():v[k]=fraction_record(x) if isinstance(x,Fraction) else {j:fraction_record(y) for j,y in x.items()} if isinstance(x,dict) else x
   output.append(dict(**fields,**v))
  return output
 return dict(groups=wrap(groups),classes=wrap(classes),positions=wrap(positions),substitution_pairs=wrap(pairs))
