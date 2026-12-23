"""A: bounded observation ledger; schema agreement is not visual truth."""
def check(o,complete):
 keys=['kind','regions','layout_cues','observations','inferences','unknowns','contradictions','unexpected_protected_or_source_problem']
 if type(o)is not dict or set(o)!=set(keys)or type(complete)is not bool:raise ValueError('ledger')
 if o['kind']not in ['COMPLETE_LAYOUT_VIEW','UNASSESSABLE_VIEW']or type(o['unexpected_protected_or_source_problem'])is not bool:raise ValueError('kind/flag')
 for key in ['observations','inferences','unknowns','contradictions']:
  if type(o[key])is not list or len(o[key])>16 or any(type(x)is not str or not 1<=len(x)<=2000 for x in o[key]):raise ValueError('notes')
 for name,prefix,types in [('regions','R',['TEXT','DRAWING','BORDER','UNCERTAIN']),('layout_cues','C',['INDENTATION','VERTICAL_GAP','INITIAL_MARK_DIFFERENCE','OTHER'])]:
  rows=o[name]
  if type(rows)is not list or len(rows)>16:raise ValueError('rows')
  for i,row in enumerate(rows):
   wanted=['id','type','vertical','horizontal','confidence','description']+(['semantic_paragraph_boundary_confirmed']if name=='layout_cues'else[])
   if type(row)is not dict or set(row)!=set(wanted)or row['id']!=prefix+str(i+1).zfill(2):raise ValueError('row/schema/order')
   if row['type']not in types or row['vertical']not in ['TOP','MIDDLE','BOTTOM','FULL']or row['horizontal']not in ['LEFT','CENTER','RIGHT','FULL']or row['confidence']not in ['HIGH','MEDIUM','LOW']or type(row['description'])is not str or not 1<=len(row['description'])<=1600:raise ValueError('row fields')
   if name=='layout_cues'and row['semantic_paragraph_boundary_confirmed']is not False:raise ValueError('semantic promotion')
 ready=complete and o['kind']=='COMPLETE_LAYOUT_VIEW'and not o['unexpected_protected_or_source_problem']
 if not ready and(o['regions']or o['layout_cues']):raise ValueError('unassessed content')
 text=[r['id']for r in o['regions']if r['type']=='TEXT'and r['confidence']=='HIGH'];cues=[r['id']for r in o['layout_cues']if r['confidence']=='HIGH']
 pred=bool(text)if ready else None;second=bool(cues)if pred is True else None
 return dict(prediction_pass=pred,secondary_layout_cue_prediction_pass=second,P1='NOT_READY_VIEW'if not ready else'COARSE_TEXT_REGION_ASSESSABLE_ONLY'if pred else'NO_HIGH_TEXT_REGION_IN_OBSERVATION',HIGH_text_region_ids=text,HIGH_layout_cue_ids=cues,H006='UNTESTED',paragraph_semantics='NOT_VERIFIED',physical_foliation='NOT_VERIFIED',leaf_boundary='NOT_VERIFIED',ink_truth='NOT_VERIFIED',language=None,key=None,meaning=None,observer_semantics_not_independently_certified=True)
