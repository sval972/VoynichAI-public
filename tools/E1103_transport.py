"""Bounded opaque original-return transport; complete value validation before once display."""
from tools.E1103_operations import *
FLOWS=('CANONICAL_PAIR','BLANK_PAIR','PAYLOAD_EXACT_BOUND','PAYLOAD_OVERFLOW_REFUSAL')

def chunk(phase,flow,seq,total,length,hexadecimal):
    assert phase in ('qualification','actual') and flow in FLOWS[:3]
    assert type(seq) is int and type(total) is int and type(length) is int
    assert 0<=seq<total<=128 and 0<length<=131072
    assert type(hexadecimal) is str and 0<len(hexadecimal)<=4096 and len(hexadecimal)%2==0
    assert all(c in '0123456789abcdef' for c in hexadecimal)
    if phase=='actual':freeze_check()
    root=BASE+'/'+phase+'/transport/'+flow
    # Every part is exclusive; strictly ordered prefixes are required.
    for i in range(seq):assert local(root+'/'+str(i)+'.json').is_file()
    for p in local(root).glob('*.json') if local(root).is_dir() else []:
        assert p.stem.isdecimal() and int(p.stem)<seq
    part=dict(seq=seq,total=total,hex=hexadecimal)
    if seq:
        first=read(root+'/0.json');assert first['total']==total
    write(root+'/'+str(seq)+'.json',part)
    # Echo the exact bounded part; the caller compares before proceeding.
    return part

def finish(phase,flow,length,expected_path):
    assert phase in ('qualification','actual') and flow in FLOWS[:3]
    root=BASE+'/'+phase+'/transport/'+flow
    first=read(root+'/0.json');total=first['total']
    paths=list(local(root).glob('*.json'));assert len(paths)==total
    parts=[read(root+'/'+str(i)+'.json') for i in range(total)]
    raw=fragment_check(parts,length);assert raw==second.assembled(parts,length)
    # Retain original full typed bytes before any value interpretation or display.
    original=root+'/original_typed_return.json'
    with local(original).open('xb') as handle:handle.write(raw)
    expected=local(expected_path).read_bytes()
    value=strict(raw);exact_return(value,expected)
    assert second.whole_return(raw,expected)==value
    # Ending-clock envelope follows complete original retention.
    write(root+'/receipt.json',dict(utc=now(),status='COMPLETE_EXACT_WHOLE_RECEIPT',
          original_typed_return=original,original_SHA256=sha(original),original_bytes=len(raw),
          display_SHA256=hashlib.sha256(expected).hexdigest(),display_bytes=len(expected),
          fragments=total,validators_agree=True,exit_code=value['exit_code'],
          original_retained_before_ending_clock_and_display=True))
    return value
