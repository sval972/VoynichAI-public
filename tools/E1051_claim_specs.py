def specifications():
 rows=[]
 def add(label,scope,path,n,description,source=None):rows.append(dict(id='C'+str(1378+len(rows)),label=label,source=source or'results/'+scope+'/v1/independent_audit.json',path=path,expected=n,description=description,operation='value'))
 for label,key,n in [('QUERIES','queries',7760),('CORRECT','recorded_correct',3434),('WRONG','recorded_wrong',3483),('ABSTAINED','recorded_abstained',843),('WRONG_LABEL_CORRECT','wrong_correct',75),('UNSUPPORTED','unsupported_queries',30)]:add('PRED_'+label,'E1045',['projection','predictions',key],n,'Fixed retired classifier '+key)
 for label,key,n in [('CELLS','logical_cells',112746240),('DISTANCES','logical_distances',60217600)]:add('PRED_'+label,'E1045',['projection','preflight',key],n,'Complete classifier logical budget '+key)
 for prefix,partition,counts in [('P','PLANE',[10,10,7720]),('W','PLANE_WRITER',[3,3,7727])]:
  for suffix,key,n in zip(['CONFLICTS','ERRORS','CEILING'],['ambiguous_groups','unavoidable_supported_errors','oracle_correct_ceiling'],counts):add('ORACLE_'+prefix+'_'+suffix,'E1046',['projection','partitions',partition,key],n,'All-answer '+partition+' oracle '+key)
 add('ORACLE_UNSUPPORTED','E1046',['projection','source','unsupported'],30,'Saved policy unsupported queries')
 add('COMPANION_BYTES','E1047',['projection','raw_bytes'],11793,'Unviewed example-refused companion raw bytes')
 add('COMPANION_OBSERVERS','E1047',['semantic_observers'],0,'No semantic observers for refused companion')
 add('COMPANION_VIEWS','E1047',['source_human_views'],0,'No companion source human views',source='data/metadata/E1047_exposure_log.json')
 for label,key,n in [('MATCHED','matched_pairs',3880),('EQUAL','matched_equal',3726),('DIFFERENT','matched_different',154),('CONTROLS','control_pairs',372480),('CONTROL_EQUAL','control_equal',156682),('GROUPS','recorded_groups',12382),('LOGICAL','logical_pairs',376360)]:add('REPEAT_'+label,'E1048',['projection',key],n,'Complete supplied TRAIN count comparison '+key)
 for label,key,n in [('TOTAL','total',29434076),('WRITER','writer',272476),('CHARACTER','character',22936434),('INTERACTION','interaction',5511246),('REPETITION','repetition',713920)]:add('VAR_'+label,'E1049',['projection','scaled_sums_of_squares',key],n,'Scaled descriptive squared variation '+key)
 add('VAR_DENOMINATOR','E1049',['projection','common_denominator'],7760,'Common denominator for scaled squared sums')
 add('VAR_TERMS','E1049',['projection','logical_terms'],19537,'Complete rational contribution terms')
 for label,key,n in [('SESSIONS','sessions',80),('ASSIGNMENTS','rank_assignments',7760),('EDGES','incidence_edges',97),('COMPONENTS','connected_components',97),('VERTICES','vertices',194),('NULLITY','additive_design_nullity',97),('ALIASES','additional_unidentified_contrasts',96),('TERMS','logical_terms',8034)]:add('RANK_'+label,'E1050',['projection',key],n,'Full label/serialization-rank design '+key)
 assert len(rows)==40 and len({r['label']for r in rows})==40;return rows
