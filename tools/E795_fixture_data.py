def cases():
    yield 'null',None
    yield 'boolean',False
    yield 'string_no_value','SECRET_SCALAR_VALUE_SENTINEL'
    yield 'empty_object',{}
    yield 'empty_list',[]
    yield 'nested_escape',{'a/b~c':[{'pagetitle':'SECRET_SCALAR_VALUE_SENTINEL','pageptr':123,'pagefile':'secret.jpg'},None,False]}
    yield 'root_gate_positive',dict(type='Document',page=[])
    yield 'root_gate_wrong_type',dict(type=[],page=[])
    yield 'root_gate_error',dict(type='X',page=[],error='SECRET_SCALAR_VALUE_SENTINEL')
    yield 'root_gate_bad_success',dict(type='X',page=[],success=False)
    yield 'lone_surrogate',dict(text=chr(0xD800))
    yield 'Unicode',dict(text='éß漢')
    yield 'dict_children',{str(i):i for i in range(34)}
    yield 'list_children',list(range(4))
    yield 'long_key',{'x'*129:False}
    yield 'long_path',{'x'*2049:False}
    yield 'depth',dict(a=dict(b=dict(c=dict(d=dict(e='SECRET_SCALAR_VALUE_SENTINEL')))))
    yield 'preview_resource',{str(i):{str(j):{str(k):0 for k in range(32)} for j in range(32)} for i in range(32)}
