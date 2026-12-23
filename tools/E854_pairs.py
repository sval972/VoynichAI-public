from tools.E853_pairs import analyze as previous

def analyze(rows,value,complete):
 base=previous(rows,value,complete);pairs=base['source_linked_pairs'];primary=[x for x in pairs if 17<=x['illustration_PDF_page']<=32 and 17<=x['name_literal']['PDF_page']<=32];inherited=[x for x in pairs if x['illustration_PDF_page']==15 and 17<=x['name_literal']['PDF_page']<=32]
 if len(primary)+len(inherited)!=len(pairs):raise ValueError('unsupported old/new source pair')
 if any(r['PDF_page']not in [15]+list(range(17,33)) for r in rows):raise ValueError('unsupported source observation')
 ready=complete and len(primary)>=2 and not base['conflicting_plate_numbers']
 return dict(P2='AT_LEAST_TWO_NEW_WINDOW_SOURCE_LINKED_CANDIDATES' if ready else 'NOT_READY_OR_PARTIAL',base_source_inventory_not_active_admission_gate=base,primary_new_window_pairs=primary,inherited_image_pairs=inherited,primary_pair_count=len(primary),inherited_pair_count=len(inherited),primary_prediction_atleast_two_new_pairs=complete and len(primary)>=2,secondary_prediction_inherited_plate362_link=any(x['plate_number']==362 for x in inherited),explicitly_exploratory_after_E853_negative=True,E853_original_negative_unchanged=True,no_botanical_truth_model_or_native_admission=True)
