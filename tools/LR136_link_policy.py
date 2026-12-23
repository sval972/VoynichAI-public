def role(label):
    s=' '.join(label.casefold().split())
    if (('search' in s or 'scrap' in s) and ('api' in s or 'documentation' in s)) or 'advanced search' in s:return 'search_doc'
    if 'microservice' in s and ('rest' in s or 'overview' in s):return 'microservice_overview'
    if 'query syntax' in s or s in ['parameters','query parameters']:return 'syntax_doc'
    return None
def selected_link(parent,stage):
    if not parent['identity_admitted'] or parent['query_syntax_complete']:return None
    links=parent['links']
    eligible=lambda l:l['documentation_link'] and not l['data_request']
    for i,l in enumerate(links):
        if eligible(l) and role(l['label']) in (['search_doc'] if stage==1 else ['search_doc','syntax_doc']):return i
    if stage==1:
        for i,l in enumerate(links):
            if eligible(l) and role(l['label'])=='microservice_overview':return i
    return None
def validate(calls,initial):
    if not calls or len(calls)>3 or calls[0]['kind']!='index' or calls[0]['args']!=initial:raise ValueError('Exact first index action, max3')
    for i,c in enumerate(calls[1:],1):
        parent=calls[i-1];selected=selected_link(parent,i)
        if c['kind']!='documentation_child' or c['parent_call_index']!=i-1 or selected is None or c['link_index']!=selected or c['args']!=parent['links'][selected]['args']:raise ValueError('First literal docs chain only')
        if set(c['args']) not in [{'open','response_length'},{'click','response_length'}]:raise ValueError('Single open/click only')
    if len(calls)<3 and selected_link(calls[-1],len(calls)) is not None:raise ValueError('Unexecuted registered available next step')
    return True
