"""Second authored full-value validators. Shared specifications do not mean external verification."""
import json, hashlib

def assembled(parts, length):
    assert isinstance(parts,list) and not isinstance(length,bool) and isinstance(length,int)
    ordered=[]
    for part in parts:
        assert isinstance(part,dict) and sorted(part)==['hex','seq','total']
        assert type(part['seq']) is int and type(part['total']) is int
        assert part['seq']==len(ordered) and part['total']==len(parts)
        h=part['hex'];assert type(h) is str and len(h) in range(2,4097,2)
        assert set(h)<=set('0123456789abcdef')
        ordered.extend([bytes(int(h[i:i+2],16) for i in range(0,len(h),2))])
    result=b''.join(ordered)
    assert len(parts)>0 and 0<len(result)<=131072 and len(result)==length
    return result

def whole_return(raw, expected):
    def unique(items):
        assert len({key for key,value in items})==len(items)
        return dict(items)
    obj=json.loads(raw.decode('utf8'),object_pairs_hook=unique,
                   parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite')))
    assert isinstance(obj,dict)
    assert type(obj['exit_code']) is int and obj['exit_code']==0
    assert obj.get('session_id',None) is None and type(obj['output']) is str
    assert bytes(ord(ch) for ch in obj['output'])==expected
    return obj

def pair(records, texts, paths, hashes):
    assert len(records)==2
    values=[]
    for i,role in enumerate(('pypdf','mupdf')):
        r=records[i]
        assert sorted(r)==sorted(['role','input','pid','parent_pid','counters','status','text','input_SHA256',
               'context_SHA256','selected_physical_page','input_preserved','context_preserved'])
        assert r['role']==role and r['status']=='COMPLETE' and r['input']==paths[i]
        assert r['text']==texts[i] and type(r['text']) is str
        assert r['input_SHA256']==hashes[i]
        assert r['input_preserved'] is True and r['context_preserved'] is True
        assert r['selected_physical_page']==3
        assert type(r['selected_physical_page']) is int and type(r['pid']) is int and type(r['parent_pid']) is int
        assert r['counters']=={'context_complete':True,'document_callbacks':1,'text_callbacks':1}
        assert r['counters']['context_complete'] is True
        assert type(r['counters']['document_callbacks']) is int and type(r['counters']['text_callbacks']) is int
        values.append(r['text'])
    v={'experiment':'E1103','role':'OWNED_SIMULATION_ONLY','physical_page':3,
       'witnesses':{'pypdf':values[0],'mupdf':values[1]}}
    data=json.dumps(v,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii')
    assert len(data)<=16384
    return data
