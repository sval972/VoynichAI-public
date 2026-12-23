def validate(calls,initial):
    if not calls or len(calls)>3 or calls[0]['kind']!='candidate' or calls[0]['args']!=initial:raise ValueError('Exact candidate, atmost3docsactions')
    for i,c in enumerate(calls):
        if c['actual_API_query']:raise ValueError('No actual catalogue/API requests during preparation')
        if set(c['args']) not in [{'open','response_length'},{'click','response_length'}]:raise ValueError('Managed documentation action only')
        key='open' if 'open' in c['args'] else 'click'
        if len(c['args'][key])!=1:raise ValueError('One target per docs action')
        if i:
            p=c['parent_call_index']
            if type(p) is not int or not 0<=p<i or c['kind']!='documentation':raise ValueError('Earlier documentation parent required')
            parent=calls[p]
            if not parent['identity_admitted'] or parent['parameters_documented']:raise ValueError('Failedparent/alreadyready stop')
            eligible=[j for j,l in enumerate(parent['links']) if l['documentation_link'] and not l['data_request']]
            previous=[x['link_index'] for x in calls[1:i] if x['parent_call_index']==p]
            remaining=[j for j in eligible if j not in previous]
            if not remaining or c['link_index']!=remaining[0] or c['args']!=parent['links'][remaining[0]]['args']:raise ValueError('First literal unused docs pointer only')
    return True
