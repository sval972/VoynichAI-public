def summarize(rows,matched,controls,p):
 matrix=[0]*25;different=[0]*9;control=[0]*25;per_writer=[]
 for r in matched:matrix[5*(r['counts'][0]-1)+r['counts'][1]-1]+=1;different[r['difference']+4]+=1
 for r in controls:
  for i,n in enumerate(r['matrix']):control[i]+=n
  pairs=[m for m in matched if m['writer']==r['writer']];per_writer.append([r['writer'],sum(m['equal']for m in pairs),len(pairs),sum(r['matrix'][i]for i in [0,6,12,18,24]),sum(r['matrix'])])
 same=sum(matrix[i]for i in [0,6,12,18,24]);other=sum(control[i]for i in [0,6,12,18,24]);n=len(matched);m=sum(control)
 assert n==p['expected_records']//2 and m==p['expected_writers']*p['expected_labels']*(p['expected_labels']-1)and sum(matrix)==sum(different)==n
 return dict(records=len(rows),recorded_groups=sum(r['groups']for r in rows),matched_pairs=n,matched_equal=same,matched_different=n-same,control_pairs=m,control_equal=other,matched_matrix_rowmajor_1_to_5=matrix,control_matrix_rowmajor_1_to_5=control,signed_difference_minus4_to4=different,per_writer_equal_total_matched_control=per_writer,logical_pairs=n+m,primary=same<n,secondary=same*m>other*n,exact_rate_cross_product_margin=same*m-other*n,provided_identities_only=True,physical_or_native_reference_admission=False)
