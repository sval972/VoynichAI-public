"""New source-scoped wrapper around preserved whole-return primitives."""
from tools.E1104_operations import *
def route(phase):
    assert phase in ('qualification','actual')
    if phase=='actual':freeze_check();guard('OP_E1104_actual_v1')
    else:
        q=read('data/metadata/E1104_qualification_v1.json')
        assert q['status']=='PASS_PREFREEZE_OWNED_ONLY';verify_map(q['code_hashes'])
        guard('OP_E1104_qualification_v1')
    return BASE+'/'+phase+'/transport'

def chunk(phase,seq,total,length,h):
    root=route(phase)
    assert type(seq) is int and type(total) is int and type(length) is int
    assert 0<=seq<total<=128 and 0<length<=131072
    assert type(h) is str and 0<len(h)<=4096 and len(h)%2==0 and all(c in '0123456789abcdef' for c in h)
    for i in range(seq):assert local(root+'/'+str(i)+'.json').is_file()
    if local(root).is_dir():
        assert all(p.stem.isdecimal() and int(p.stem)<seq for p in local(root).glob('*.json'))
    if seq:assert read(root+'/0.json')['total']==total
    part=dict(seq=seq,total=total,hex=h);write(root+'/'+str(seq)+'.json',part)
    return part

def finish(phase,length):
    root=route(phase);total=read(root+'/0.json')['total']
    assert len(list(local(root).glob('*.json')))==total
    parts=[read(root+'/'+str(i)+'.json') for i in range(total)]
    raw=fragment_check(parts,length);assert raw==second.assembled(parts,length)
    with local(root+'/original_typed_return.json').open('xb') as handle:handle.write(raw)
    expected=local(BASE+'/'+phase+'/prepared/display.bin').read_bytes()
    v=strict(raw);exact_return(v,expected);assert second.whole_return(raw,expected)==v
    write(root+'/receipt.json',dict(utc=now(),status='COMPLETE_EXACT_WHOLE_RECEIPT',original_SHA256=sha(root+'/original_typed_return.json'),
          display_SHA256=hashlib.sha256(expected).hexdigest(),display_bytes=len(expected),
          original_bytes=len(raw),fragments=total,validators_agree=True,original_retained_before_ending_clock_and_display=True))
    return v
