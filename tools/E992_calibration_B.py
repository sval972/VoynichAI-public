from tools.E991_calibration_B import analyse as original
from tools.E991_calibration_B import distance
from tools.E992_vertices_B import certify
def analyse(a,b,chunks,spans,cap=1000000,universal_D_cap=4096,count_bits=4096):
 value=original(a,b,chunks,spans,cap,universal_D_cap);positions=[];a_position=b_position=0
 for index in range(len(chunks)-1):
  prefix_size=len(chunks[index]);start=[a_position+prefix_size,b_position+prefix_size];end=[start[0]+len(spans[index][0]),start[1]+len(spans[index][1])];positions.extend([start,end]);a_position,b_position=end
 calculated=certify(a,b,positions,cap,count_bits);assert calculated['distance']==value['global_cost'];events=[]
 for index in range(len(spans)):
  first=calculated['mandatory'][2*index];last=calculated['mandatory'][2*index+1]
  events.append({'ordinal':index,'start':positions[2*index],'end':positions[2*index+1],'start_mandatory':first,'end_mandatory':last,'both_forced':None if first is None or last is None else bool(first and last)})
 kinds=[event['both_forced']for event in events]
 necessity={'status':calculated['status'],'total_paths':calculated['total_paths'],'count_censored':calculated['count_censored'],'span_events':events,'span_total':len(spans),'distinct_queried_vertices':len(set(map(tuple,positions))),'all_spans_forced':False if any(v is False for v in kinds)else None if len(kinds)==0 or any(v is None for v in kinds)else True}
 return {**value,'boundary_necessity':necessity}
