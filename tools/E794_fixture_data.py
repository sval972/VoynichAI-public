"""Deterministic synthetic trees; never reads a source or issues requests."""
from copy import deepcopy
def page(ptr=1,title='Leaf',file='leaf.jpg'):return dict(pagetitle=title,pagefile=file,pageptr=ptr)
def tree_cases():
    basic=dict(type='Document',page=[page()])
    yield 'one_page',basic,True
    yield 'nested_order_escape',dict(type='Monograph',node=[dict(nodetitle='Ars Notaria',page=[page('00'),page(0),page('0')]),{'a/b~c':[page(4,'ARS NOTORIA','../retained-not-followed.jpg')]}],unknown={'x':[]}),True
    yield 'typed_duplicates',dict(type='Document',page=[page(0),page('0'),page('00'),page(0),page('0')]),True
    yield 'lone_surrogate',dict(type='Document',node=dict(nodetitle=chr(0xD800),page=[page(7,chr(0xD800))])),True
    for label,v in [('list',[]),('empty',{}),('error',dict(error='x')),('false_success',{**basic,'success':False}),('no_type',dict(page=[page()])),('empty_type',{**basic,'type':''}),('no_root_page_or_node',dict(type='Document',other=[page()])),('no_pages',dict(type='Document',page=[])),('bad_node',{**basic,'nodetitle':2})]:yield label,v,False
    for patch in [dict(pagetitle=''),dict(pagefile=[]),dict(pageptr=True),dict(pageptr=-1),dict(pageptr='１２'),dict(pageptr='1'*11),dict(pageptr=None)]:yield 'bad_page_'+str(len(patch))+repr(patch),dict(type='Document',page=[{**page(),**patch}]),False
    for key in ['pagetitle','pagefile','pageptr']:
        p=page();del p[key];yield 'missing_'+key,dict(type='Document',page=[p]),False
    at64=page()
    for _ in range(62):at64=[at64]
    yield 'depth64_boundary',dict(type='Document',page=[at64]),False
    # The page object may sit at depth64, but its scalar children are depth65.
    inside=page()
    for _ in range(61):inside=[inside]
    yield 'depth63_page_depth64_scalars',dict(type='Document',page=[inside]),True
    yield 'over_values',dict(type='Document',page=[page()],extra=[0]*100000),False
    yield 'queue_bound',dict(type='Document',page=[page()],extra=[0]*100001),False
    yield 'page_and_index_bound',dict(type='Document',page=[page(i) for i in range(5001)]),False
    yield 'repeated_long_path_resource',dict(type='Document',node={'x'*200000:[page(1),page(2),page(3)]}),False
    yield 'exact_phrase_spacing',dict(type='Document',page=[page(1,'ars  notaria; ars-notoria')]),True
