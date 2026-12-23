import re,itertools
from tools import E1046_io_v2 as io,E1046_data_v2 as data
from tools.E1039_container import rows
def descriptor(d,p,out,partial=False):
 assert type(d)is dict and set(d)=={'path','receipt','path_SHA256','receipt_SHA256'}and all(io.local(d[k]).is_relative_to(io.local(out))for k in ['path','receipt'])and io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt']);assert r['compressed_bytes']<=p['ledger_compressed_cap']+1 and io.sha(d['path'])==r['compressed_SHA256']and io.local(d['path']).stat().st_size==r['compressed_bytes']
 if r['status']=='INCOMPLETE_CONTAINER':assert partial;return None
 return rows(d['path'],r,p,partial)
def check_group(g,partition,ordinal,records):
 keys=set('partition ordinal bits writer_label members size label_counts max_count max_labels ambiguous unavoidable_supported_errors observed_prediction_values observed_correct'.split());assert type(g)is dict and set(g)==keys and g['partition']==partition and type(g['ordinal'])is int and g['ordinal']==ordinal and type(g['bits'])is str and re.fullmatch('[0-9a-f]{64}',g['bits'])is not None
 members=g['members'];assert type(members)is list and members and all(type(i)is int and 0<=i<len(records)for i in members)and members==sorted(set(members));writer=g['writer_label'];assert(writer is None if partition=='PLANE'else type(writer)is int)
 labels={};values=set();correct=0
 for i in members:
  r=records[i];assert r['bits']==g['bits']and r['bits']is not None and(partition=='PLANE'or r['header'][2]==writer);label=r['header'][0];labels[label]=labels.get(label,0)+1;values.add(r['prediction']);correct+=r['prediction_correct']
 maximum=max(labels.values());assert type(g['size'])is int and g['size']==len(members)and type(g['max_count'])is int and g['max_count']==maximum and type(g['ambiguous'])is bool and g['ambiguous']is(len(labels)>1)and type(g['unavoidable_supported_errors'])is int and g['unavoidable_supported_errors']==len(members)-maximum and type(g['observed_correct'])is int and g['observed_correct']==correct
 assert g['label_counts']==[[k,labels[k]]for k in sorted(labels)]and all(type(k)is int and type(n)is int for k,n in g['label_counts'])and g['max_labels']==sorted(k for k,n in labels.items()if n==maximum)and all(type(k)is int for k in g['max_labels'])and g['observed_prediction_values']==([None]if None in values else[])+sorted(k for k in values if k is not None)and all(v is None or data.label(v)for v in g['observed_prediction_values'])
 if partition=='PLANE_WRITER':assert len(values)==1 and correct==labels.get(next(iter(values)),0)and correct<=maximum
 return(g['bits'],writer)
def audit(values,p,out):
 source,summary=data.load(p,'A');other,other_summary=data.load(p,'B');assert source==other and summary==other_summary;parts=None;equal=None
 if values[0]['status']=='CENSORED_LOGICAL_MEMBERSHIPS':assert summary['logical_memberships']>p['logical_membership_cap']and all(v['groups_evaluated']==0 and not v['partitions']for v in values)
 else:
  assert all(v['status']=='COMPLETE'and set(v['partitions'])=={'PLANE','PLANE_WRITER'}for v in values)and summary['logical_memberships']<=p['logical_membership_cap'];parts={};supported={r['ordinal']for r in source if r['bits']is not None};sentinel=object()
  for partition in ['PLANE','PLANE_WRITER']:
   streams=[descriptor(v['partitions'][partition],p,out)for v in values];seen=set();keys=set();last_first=-1;stats=dict(supported=0,groups=0,ambiguous_groups=0,affected_records=0,oracle_correct_ceiling=0,unavoidable_supported_errors=0,forced_unsupported_errors=summary['unsupported'],all_query_ceiling_misses=0,ceiling_half_correct_feasible=False,original_observed_correct=0)
   for i,(left,right)in enumerate(itertools.zip_longest(*streams,fillvalue=sentinel)):
    assert left is not sentinel and right is not sentinel and left==right;key=check_group(left,partition,i,source);members=left['members'];assert key not in keys and not seen.intersection(members)and members[0]>last_first;last_first=members[0];keys.add(key);seen.update(members);stats['groups']+=1;stats['supported']+=len(members);stats['oracle_correct_ceiling']+=left['max_count'];stats['unavoidable_supported_errors']+=left['unavoidable_supported_errors'];stats['original_observed_correct']+=left['observed_correct']
    if left['ambiguous']:stats['ambiguous_groups']+=1;stats['affected_records']+=len(members)
   assert seen==supported and stats['supported']==summary['supported']and stats['original_observed_correct']==summary['original_recorded_correct'];stats['all_query_ceiling_misses']=summary['records']-stats['oracle_correct_ceiling'];stats['ceiling_half_correct_feasible']=2*stats['oracle_correct_ceiling']>=summary['records'];parts[partition]=stats
  assert parts['PLANE_WRITER']['oracle_correct_ceiling']>=parts['PLANE']['oracle_correct_ceiling']and summary['original_recorded_correct']<=parts['PLANE_WRITER']['oracle_correct_ceiling'];assert all(v['groups_evaluated']==sum(s['groups']for s in parts.values())for v in values);equal=True
 result=data.projection(summary,parts);assert all(v['projection']==result for v in values);return result,equal
