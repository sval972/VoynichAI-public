"""B: separate exact field/ID validation and observation predicates."""
def check(x,full):
 if type(full)!=bool or type(x)!=dict or sorted(x)!=sorted(['kind','regions','layout_cues','observations','inferences','unknowns','contradictions','unexpected_protected_or_source_problem']):raise ValueError('object')
 if type(x['unexpected_protected_or_source_problem'])!=bool or x['kind']not in ('COMPLETE_LAYOUT_VIEW','UNASSESSABLE_VIEW'):raise ValueError('readiness')
 for label in ('observations','inferences','unknowns','contradictions'):
  values=x[label]
  if type(values)!=list or len(values)>16:raise ValueError('note list')
  for value in values:
   if type(value)!=str or len(value)==0 or len(value)>2000:raise ValueError('note value')
 high_text=[];high_cues=[]
 for category in ('regions','layout_cues'):
  rows=x[category]
  if type(rows)!=list or len(rows)>16:raise ValueError('row count')
  n=1
  for row in rows:
   fields=['id','type','vertical','horizontal','confidence','description']
   if category=='layout_cues':fields.append('semantic_paragraph_boundary_confirmed')
   if type(row)!=dict or sorted(row)!=sorted(fields):raise ValueError('fields')
   prefix='R'if category=='regions'else'C'
   if row['id']!=prefix+format(n,'02d'):raise ValueError('identifier')
   n+=1
   if row['vertical']not in ('TOP','MIDDLE','BOTTOM','FULL')or row['horizontal']not in ('LEFT','CENTER','RIGHT','FULL')or row['confidence']not in ('HIGH','MEDIUM','LOW'):raise ValueError('locations/grade')
   if type(row['description'])!=str or len(row['description'])<1 or len(row['description'])>1600:raise ValueError('description')
   if category=='regions':
    if row['type']not in ('TEXT','DRAWING','BORDER','UNCERTAIN'):raise ValueError('region type')
    if row['type']=='TEXT'and row['confidence']=='HIGH':high_text.append(row['id'])
   else:
    if row['type']not in ('INDENTATION','VERTICAL_GAP','INITIAL_MARK_DIFFERENCE','OTHER')or row['semantic_paragraph_boundary_confirmed']is not False:raise ValueError('cue/semantic')
    if row['confidence']=='HIGH':high_cues.append(row['id'])
 usable=full is True and x['kind']=='COMPLETE_LAYOUT_VIEW'and x['unexpected_protected_or_source_problem']is False
 if not usable and(len(x['regions'])>0 or len(x['layout_cues'])>0):raise ValueError('unassessed source observation')
 primary=(len(high_text)>0)if usable else None;secondary=(len(high_cues)>0)if primary is True else None
 stage='NOT_READY_VIEW'if not usable else'COARSE_TEXT_REGION_ASSESSABLE_ONLY'if primary else'NO_HIGH_TEXT_REGION_IN_OBSERVATION'
 return dict(prediction_pass=primary,secondary_layout_cue_prediction_pass=secondary,P1=stage,HIGH_text_region_ids=high_text,HIGH_layout_cue_ids=high_cues,H006='UNTESTED',paragraph_semantics='NOT_VERIFIED',physical_foliation='NOT_VERIFIED',leaf_boundary='NOT_VERIFIED',ink_truth='NOT_VERIFIED',language=None,key=None,meaning=None,observer_semantics_not_independently_certified=True)
