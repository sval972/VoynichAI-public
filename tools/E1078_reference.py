"""Separate assertion/URI scanner, no producer or urllib imports; still not a second historian."""
def check(value,original,raised=False):
    assert isinstance(raised,bool)
    assert type(value)==dict and sorted(value)==sorted(['flags','primary','digital_URI','anchors','explanation','semantic_observers','source_identity','usable_metadata_window'])
    flags=value['flags'];assert type(flags)==dict and sorted(flags)==sorted(['identity','same_text_relation','record_specific_digital_pointer'])
    for v in flags.values():assert v is None or type(v)==bool
    i,t,p=(flags[k]for k in ['identity','same_text_relation','record_specific_digital_pointer'])
    result=None
    if i is True and t is True:result=True
    if i is False or t is False:result=False
    assert value['primary']is result and type(value['semantic_observers'])==int and value['semantic_observers']==1 and value['source_identity']=='CATALOGUE_ASSERTIONS_ONLY'
    assert type(value['usable_metadata_window'])==bool and type(value['explanation'])==str and 1<=len(value['explanation'])<=4000
    anchors=value['anchors'];assert type(anchors)==dict and sorted(anchors)==sorted(['identity','same_text_relation','pointer_context'])
    words=0
    for s in anchors.values():
        assert s is None or type(s)==str and 1<=len(s)<=240
        if s is not None:words+=len(s.split())
    assert words<=25
    stack=[original];strings=[]
    while stack:
        x=stack.pop()
        if type(x)==str:strings.append(x)
        elif type(x)==list:stack.extend(x)
        elif type(x)==dict:stack.extend(x.values())
    for s in anchors.values():
        if s is not None:assert any(s in text for text in strings)
    for k in ['identity','same_text_relation']:
        if flags[k]is not None:assert value['usable_metadata_window']and anchors[k]is not None
    if i is True:
        tokens=[];current=''
        for c in anchors['identity']+' ':
            if c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789':current+=c
            else:
                if current:tokens.append(current);current=''
        assert '10037'in tokens
    if t is not None:assert i is True
    if p is not None:assert value['usable_metadata_window']
    if p is True:
        assert i is True and anchors['pointer_context']is not None
        uri=value['digital_URI'];assert type(uri)==str and 1<=len(uri)<=4096 and uri[:8]=='https://'
        assert all(ord(c)>=33 and not c.isspace()and c not in'"<>`\\'for c in uri)
        rest=uri[8:];host,slash,tail=rest.partition('/');assert slash and host in ['bl.uk','www.bl.uk','iiif.bl.uk','bl.digirati.io']
        path='/'+tail.split('#',1)[0].split('?',1)[0]
        assert path not in ['', '/', '/manuscripts','/manuscripts/','/manifest','/manifest/']
        if path in ['/uv','/uv/','/viewer','/viewer/']:
            suffix=rest[len(host)+len(path):];fields=suffix.replace('#','&').replace('?','&').split('&');qualified=False
            for field in fields:
                key,equal,content=field.partition('=')
                if equal and key in ['manifest','ref','id']and content:qualified=True
            assert qualified
        before='"\x27([{<`,†⧉【';after='"\x27)]}>`,†⧉】';found=False
        for text in strings:
            for at in range(len(text)-len(uri)+1):
                if text.startswith(uri,at):
                    end=at+len(uri)
                    if(at==0 or text[at-1].isspace()or text[at-1]in before)and(end==len(text)or text[end].isspace()or text[end]in after):found=True
        assert found
    else:assert value['digital_URI']is None
    bad=raised or(type(original)==dict and original.get('isError')is True)or not value['usable_metadata_window']
    if bad:assert i is None and t is None and p is None and result is None and value['digital_URI']is None and all(x is None for x in anchors.values())
    return dict(mechanical_check='PASS',primary=result,semantic_observers=1,independent_semantic_verification=False,digital_pointer_does_not_gate_primary=True,physical_same_word_or_image_truth=False,native_or_encoder_admitted=False,quoted_anchor_words=words)
