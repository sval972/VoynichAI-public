from tools.E794_fixture_data import tree_cases,page
def cases():
    for name,v,expected in tree_cases():yield 'old_'+name,v,expected
    for label,ready in [({},True),('',True),('Ars Notaria',True),({'x':1},False),([],False),([1],False),(None,False),(False,False),(0,False)]:
        yield 'node_label_'+repr(label),dict(type='Document',node=dict(nodetitle=label,page=[page()])),ready
    yield 'nested_empty_and_string',dict(type='Monograph',node=dict(nodetitle={},node=[dict(nodetitle='x',page=[page(0),page('0')]),dict(nodetitle={},page=[page('00')])])),True
