from tools.E853_pairs_reference import verify as previous

def verify(rows,value,complete,result):
 base=result.get('base_source_inventory_not_active_admission_gate')
 if base is None or not previous(rows,value,complete,base):return False
 if any(type(r['PDF_page'])!=int or r['PDF_page']not in (15,*range(17,33)) for r in rows):return False
 fresh=[];old=[]
 for x in base['source_linked_pairs']:
  image=x['illustration_PDF_page'];name=x['name_literal']['PDF_page']
  if image in range(17,33) and name in range(17,33):fresh.append(x)
  elif image==15 and name in range(17,33):old.append(x)
  else:return False
 expected=dict(P2='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES' if complete and len(fresh)>1 and not base['conflicting_plate_numbers'] else 'NOT_READY_OR_PARTIAL',base_source_inventory_not_active_admission_gate=base,primary_new_window_pairs=fresh,inherited_image_pairs=old,primary_pair_count=len(fresh),inherited_pair_count=len(old),primary_prediction_atleast_two_new_pairs=complete and len(fresh)>1,secondary_prediction_inherited_plate362_link=any(x['plate_number']==362 for x in old),explicitly_exploratory_after_E853_negative=True,E853_original_negative_unchanged=True,no_botanical_truth_model_or_native_admission=True)
 return result==expected
