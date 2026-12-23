"""Literal source-audit comparison: uncertified handwriting cannot become truth."""
def compare_word(original, observation):
    if not isinstance(original,str) or not isinstance(observation,dict):raise TypeError('typed literal/source observation required')
    candidates=observation.get('source_candidates');certified=observation.get('literal_certified')
    if not isinstance(candidates,list) or not candidates or len(candidates)>2 or any(not isinstance(x,str) or not x for x in candidates) or len(set(candidates))!=len(candidates):raise ValueError('bounded distinct nonempty literal alternatives required')
    if type(certified) is not bool:raise TypeError('explicit certified boolean required')
    if certified and len(candidates)!=1:raise ValueError('multiple alternatives cannot be certified literal')
    return 'UNKNOWN' if not certified else ('PASS' if original==candidates[0] else 'FAIL')

def aggregate(statuses):
    statuses=tuple(statuses)
    if not statuses or any(x not in ('PASS','FAIL','UNKNOWN') for x in statuses):raise ValueError('nonempty three-state comparison required')
    return 'FAIL' if 'FAIL' in statuses else ('UNKNOWN' if 'UNKNOWN' in statuses else 'PASS')
