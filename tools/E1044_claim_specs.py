def specifications():
 rows=[]
 def add(label,scope,path,value,description,source=None):rows.append(dict(id='C'+str(1338+len(rows)),label=label,source=source or'results/'+scope+'/v1/independent_audit.json',path=path,expected=value,description=description,operation='value'))
 for label,key,n in [('NEW_MAP_CASES','cases',729),('NEW_MAP_SUPPORTED','supported',720),('NEW_MAP_UNSUPPORTED','unsupported',9)]:add(label,'E1027',['projection',key],n,'Source-free new-map finite '+key)
 for label,key,n in [('NEW_FIT_PAIRS','pairs',52),('NEW_FIT_GROUPS','groups',26),('NEW_FIT_CELLS','score_cells',104),('NEW_FIT_MARGINS','positive_margins',14),('NEW_FIT_RECORDED','positive_recorded',22)]:add(label,'E1028',['projection',key],n,'New fixed canvas DEVELOPMENT '+key)
 for label,key,n in [('OPAQUE_MEMBERS','complete_members',2),('OPAQUE_BYTES','measured_total_bytes',7137767),('OPAQUE_PARSES','text_or_record_parses',0)]:add(label,'E1037',['projection',key],n,'Opaque two-member stage '+key)
 for label,key,n in [('ROUTE_HEADERS','headers',11640),('ROUTE_TRAIN','trn_records',7760),('ROUTE_TEST','tst_records',3880),('ROUTE_TRAIN_WRITERS','trn_writers',40),('ROUTE_TEST_WRITERS','tst_writers',20),('TEST_BODY_DECODES','test_character_or_body_decodes',0),('ROUTE_SCHEMA_PARSES','coordinate_or_schema_parses',0)]:add(label,'E1038',['projection',key],n,'Limited frozen header-role stage '+key)
 for label,key,n in [('GRAMMAR_RECORDS','records',7760),('GRAMMAR_WRITERS','writers',40),('GRAMMAR_CHARACTERS','characters',97),('GRAMMAR_GROUPS','strokes',12382),('GRAMMAR_POINTS','points',452796),('GRAMMAR_DUPLICATES','consecutive_duplicate_points',88198),('GRAMMAR_NEGATIVE','negative_coordinate_tokens',18),('GRAMMAR_MATRIX','matrix_rows',7760)]:add(label,'E1039',['projection',key],n,'Complete TRAIN-only grammar '+key)
 add('COMPONENT_BUDGET','E1040',['projection','preflight','logical_pairs'],3446885,'Complete TRAIN model segment-pair budget')
 for label,key,n in [('COMPONENT_REDUCED','reduced_component_records',1433),('COMPONENT_DISJOINT','all_groups_disjoint_multi_records',2324),('COMPONENT_EDGES','intersection_edges',1599)]:add(label,'E1040',['projection','geometry',key],n,'Exact model grouping '+key)
 add('INTEGER_BUDGET','E1042',['projection','preflight','logical_pairs'],7182665,'Full recorded-point/other-group logical budget')
 for label,key,n in [('INTEGER_RECORDS','incident_records',16),('INTEGER_PAIRS','positive_ordered_pairs',19)]:add(label,'E1042',['projection','incidence',key],n,'Recorded integer-point incidence '+key)
 for label,key,n in [('GENERATED_POINTS','generated_point_count',93),('GENERATED_GROUPS','generated_group_count',2),('ORIGINAL_GROUPS','original_group_count',3),('GENERATED_BYTES','generated_record_bytes',1027)]:add(label,'E1042',['projection','construction',key],n,'First-witness generated alternative '+key)
 add('UNREAD_SCALARS','E1043',['frame','sizes','representation_scalars'],17892,'Cap-refused unread managed representation scalars')
 add('FROZEN_SOURCE_CAP','E1043',['representation_scalar_cap'],16384,'Frozen whole-source scalar cap',source='data/metadata/E1043_input_spec.json')
 add('UNREAD_SOURCE_VIEWS','E1043',['source_human_views'],0,'No source human views in cap-refused scope',source='data/metadata/E1043_exposure_log.json')
 assert len(rows)==40 and len({r['label']for r in rows})==len(rows)
 return rows
