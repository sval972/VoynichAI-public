def specifications():
 rows=[]
 def add(label,scope,path,n,description,operation='value',field=None):
  row=dict(id='C'+str(1418+len(rows)),label=label,source='results/'+scope+'/v1/independent_audit.json',path=path,expected=n,description=description,operation=operation)
  if field is not None:row['field']=field
  rows.append(row)
 for label,key,n in [('PROFILES','profiles',19525),('ZERO','zero_delta',1135),('POSITIVE','positive_delta',5380),('NEGATIVE','negative_delta',13010),('NONDEGENERATE','strictly_nondegenerate_profiles',1089)]:add('MIX_'+label,'E1054',['projection','counts',key],n,'Exact constructed independent-position family '+key)
 add('PDF_ENTRIES','E1056',['projection','named_entry_count'],0,'Complete agreeing cached-PDF embedded-directory entries')
 add('API_ENTRIES','E1057',['projection','entry_count'],1,'Complete fixed version-record response entries')
 add('DESIGN_VIEWS','E1058',['projection'],6,'Related saved metadata views, not independent replications','length')
 for label,key,n in [('RANK','rank',11),('FULL_RANK','full_design_rank',14),('NULLITY','nullity',5),('ALIASES','additional_aliases',3),('COMPLETION','minimum_additional_profile_rows',3)]:add('DESIGN_'+label,'E1058',['projection',0,'design',key],n,'Common hypothetical additive design '+key)
 add('DESIGN_CONTRASTS','E1058',['projection',0,'design','contrasts'],41,'Complete retained within-field contrasts','length')
 add('DESIGN_ESTIMABLE','E1058',['projection',0,'design','contrasts'],25,'Contrasts algebraically estimable under the declared additive model','count_true','estimable')
 add('HISTORY_FILES','OP012',['projection','coverage','selected_files'],1453,'Frozen authored metadata files in optional occurrence supplement')
 add('HISTORY_OCCURRENCES','OP012',['projection','records'],2271,'Separate literal scalar occurrences, not source identities','length')
 add('PACKET_CASES','OP013',['case_count'],6,'Unchanged printed-control cases in local unannotated packet')
 add('PACKET_REVIEWERS','OP013',['reviewer_count'],0,'Actual reviewers in the packet-preparation scope')
 add('PACKET_IMAGE_VIEWS','OP013',['source_image_human_views'],0,'New source-image human views in packet preparation')
 assert len(rows)==20 and len({r['label']for r in rows})==20;return rows
