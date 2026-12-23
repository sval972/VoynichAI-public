from tools.E991_calibration_A import analyse as original
from tools.E991_calibration_A import distance
from tools.E992_vertices_A import certify
def analyse(a,b,chunks,spans,cap=1000000,universal_D_cap=4096,count_bits=4096):
 old=original(a,b,chunks,spans,cap,universal_D_cap);i=j=0;queries=[]
 for k,pair in enumerate(spans):
  i+=len(chunks[k]);j+=len(chunks[k]);queries.append([i,j]);i+=len(pair[0]);j+=len(pair[1]);queries.append([i,j])
 result=certify(a,b,queries,cap,count_bits);assert result['distance']==old['global_cost'];events=[]
 for k in range(len(spans)):
  left,right=result['mandatory'][2*k:2*k+2];events.append(dict(ordinal=k,start=queries[2*k],end=queries[2*k+1],start_mandatory=left,end_mandatory=right,both_forced=None if left is None or right is None else left and right))
 flags=[e['both_forced']for e in events];all_forced=False if False in flags else None if not flags or None in flags else True
 necessity=dict(status=result['status'],total_paths=result['total_paths'],count_censored=result['count_censored'],span_events=events,span_total=len(spans),distinct_queried_vertices=len({tuple(q)for q in queries}),all_spans_forced=all_forced)
 return dict(**old,boundary_necessity=necessity)
