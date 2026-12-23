"""Supported supplied spelling; never physical-unit or semantic certification."""
def decide_spelling(graph):
    if not isinstance(graph,dict) or graph.get('status') not in ('COMPLETE','CENSORED'):raise ValueError('Qualified graph result required')
    total=graph['exact_route_count'];routes=graph['retained_routes'];sequences=graph['retained_sequences'];status=graph['status']
    if type(total) is not int or total<0:raise ValueError('Exact nonnegative route count')
    if status=='COMPLETE' and (graph['retained_sequences_exhaustive'] is not True or len(routes)!=total):raise ValueError('Complete graph must retain exhaustive routes/sequences')
    if status=='CENSORED' and graph['retained_sequences_exhaustive'] is not False:raise ValueError('Incomplete graph cannot claim exhaustive sequences')
    if status=='CENSORED':reason='CENSORED'
    elif total==0:reason='NO_PATH'
    elif len(sequences)!=1:reason='SEQUENCE_AMBIGUITY'
    elif not sequences[0]:reason='BLANK'
    else:reason='SUPPORTED_UNIQUE_SPELLING'
    supported=reason=='SUPPORTED_UNIQUE_SPELLING'
    return dict(supported_sequence=list(sequences[0]) if supported else None,refused=not supported,reason=reason,graph_partition_unique=status=='COMPLETE' and total==1,exact_graph_routes=total,not_physical_truth_or_translation=True)
