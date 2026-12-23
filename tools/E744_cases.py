def cases():
    specs=[('A','ab',['a','b'],[0,1],[]),('B','abc',['a','bb'],[0,0],[]),('C','abc',['a','ab','bb'],[0,0],[]),('D','abc',['a','b'],[0],[('a','a','c')]),('E','abc',['a','b'],[0,0],[('a','','c')]),('F','abc',['ab'],[0,0],[]),('G','abc',['ab','ba'],[0,1,0],[]),('H','abc',['a','bb'],[0,1],[]),('I','abc',['ab','bc','ca'],[0,1,0,2],[])]
    return [dict(id=name,alphabet=list(alphabet),words=words,ciphertext=cipher,rules=[dict(id='R'+str(i),u=u,v=v,w=w) for i,(u,v,w) in enumerate(rules)]) for name,alphabet,words,cipher,rules in specs]
