"""Independent bounded authority/root-path proof B; no urllib or A import."""
def project(value):
    names=['literal_href','literal_supplied_base','parent_index_URL','expected_derived_URL']
    if type(value)!=dict or sorted(value)!=sorted(names):raise ValueError('Origin fields')
    alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._~:/[]@!$&()*+,;=%-"
    for item in value.values():
        if type(item)!=str or not 1<=len(item)<=2048 or not item.isascii()or any(c not in alphabet for c in item):raise ValueError('Literal type/characters')
        i=0
        while i<len(item):
            if item[i]=='%':
                if i+2>=len(item)or any(c not in '0123456789ABCDEFabcdef'for c in item[i+1:i+3]):raise ValueError('Percent')
                i+=3
            else:i+=1
    base=value['literal_supplied_base'];path=value['literal_href'];expected=value['expected_derived_URL']
    if base!=value['parent_index_URL']or not base.startswith('https://')or not expected.startswith('https://'):raise ValueError('Base/proposed scheme')
    authority=base[8:].split('/',1)[0];target_authority=expected[8:].split('/',1)[0]
    if authority not in ('blissymbolics.org','www.blissymbolics.org')or target_authority not in ('blissymbolics.org','www.blissymbolics.org'):raise ValueError('Exact authority')
    if not path.startswith('/')or path.startswith('//')or ':'in path:raise ValueError('Root-relative')
    for segment in path.split('/'):
        if segment=='.'or segment=='..':raise ValueError('Dot segment')
    result='https://'+authority+path
    return {'literal_supplied_base':base,'literal_href':path,'parent_index_URL':value['parent_index_URL'],'raw_HTTPS_authority':authority,'derived_URL':result,'expected_derived_URL':expected,'proposed_URI_matches':result==expected,'origin_kind':'DERIVED_FROM_LITERAL_ROOT_RELATIVE_REFERENCE','percent_decoding_or_source_path_repair':False,'new_source_requests':0}
