"""OWNED-only document gate and complete witness/payload contract. No source mode."""
from pathlib import Path
import sys, json, hashlib, os, time
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read, write, sha, now, local
BASE = 'results/E1103/v1'
SPEC = 'data/metadata/E1103_input_spec.json'
INDEX = 'data/metadata/E1103_context_index_v1.json'
ROLES = ('pypdf', 'mupdf')
INPUTS = {
    'canonical': 'output/pdf/E1103_owned_v1/canonical.pdf',
    'blank': 'output/pdf/E1103_owned_v1/blank.pdf',
    'encrypted': 'output/pdf/E1103_owned_v1/encrypted.pdf',
    'corrupt': BASE + '/owned/corrupt.bin',
}

def strict(raw):
    def pairs(items):
        d = {}
        for k,v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    def invalid(v): raise ValueError('nonfinite JSON')
    return json.loads(raw.decode('utf8'), object_pairs_hook=pairs, parse_constant=invalid)

def ascii_json(v):
    return json.dumps(v, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')

def fingerprint(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def lexical(request):
    # No Path construction, resolve, stat, reader import or document callback here.
    if type(request) is not dict or set(request) != {'mode','role','input','action','capsule'}:
        raise ValueError('request fields')
    if request['mode'] != 'OWNED_SIMULATION' or request['role'] not in ROLES:
        raise ValueError('no actual source mode')
    if type(request['input']) is not str or request['input'] not in INPUTS.values():
        raise ValueError('input not exact owned allowlist')
    if request['action'] not in ('normal','raise','missing','sleep'):
        raise ValueError('action')
    if type(request['capsule']) is not str: raise ValueError('capsule')
    return True

def load_reader(role):
    spec = read(SPEC)
    assert sys.executable.replace('\\','/').casefold() == spec['bundled'].casefold()
    if role == 'pypdf':
        import pypdf as mod
        assert mod.__version__ == '6.10.0'
    else:
        sys.path.insert(0, str(R / spec['vendor_target']))
        import pymupdf as mod
        assert mod.VersionBind == '1.26.3'
        assert Path(mod.__file__).resolve().is_relative_to((R / spec['vendor_target']).resolve())
    return mod

def gate(request, counters):
    lexical(request)
    index = read(INDEX)
    entry = index['readers'][request['role']]
    # Only trusted canonical capsule is opened, never a request-selected foreign path.
    if request['capsule'] != entry['path']: raise ValueError('capsule selection')
    if sha(entry['path']) != entry['sha256']: raise ValueError('capsule identity')
    capsule = read(entry['path'])
    if capsule['role'] != request['role'] or capsule['executable'].casefold() != sys.executable.replace('\\','/').casefold():
        raise ValueError('wrong context')
    assert capsule['version'] == sys.version
    for p,h in capsule['files'].items():
        if fingerprint(p) != h: raise ValueError('selected context file changed')
    module = load_reader(request['role'])
    if module.__file__.replace('\\','/') != capsule['reader_module_origin']:
        raise ValueError('reader origin')
    counters['context_complete'] = True
    return module, capsule

def witness(request):
    counters = dict(context_complete=False, document_callbacks=0, text_callbacks=0)
    record = dict(role=request.get('role'), input=request.get('input'), pid=os.getpid(),
                  parent_pid=os.getppid(), counters=counters, status='REFUSED', text=None)
    try:
        module, capsule = gate(request, counters)
        path = request['input']
        manifest = read('data/metadata/E1103_owned_fixture_manifest_v1.json')
        before = sha(path)
        assert before == manifest['inputs'][path]
        if request['action'] == 'raise': raise RuntimeError('owned failure before document')
        if request['action'] == 'missing': return None
        if request['action'] == 'sleep': time.sleep(120)
        counters['document_callbacks'] += 1
        if request['role'] == 'pypdf':
            with local(path).open('rb') as handle:
                document = module.PdfReader(handle, strict=True)
                assert not document.is_encrypted and len(document.pages) == 3
                counters['text_callbacks'] += 1
                text = document.pages[2].extract_text()
        else:
            with module.open(local(path)) as document:
                assert not document.needs_pass and not document.is_encrypted
                assert not document.is_repaired and document.page_count == 3
                counters['text_callbacks'] += 1
                text = document[2].get_text('text', sort=False)
        assert type(text) is str and len(text.encode('utf8')) <= read(SPEC)['private_witness_bytes_max']
        assert sha(path) == before
        for p,h in capsule['files'].items(): assert fingerprint(p) == h
        record.update(status='COMPLETE', text=text, input_SHA256=before,
                      context_SHA256=sha(request['capsule']), selected_physical_page=3,
                      input_preserved=True, context_preserved=True)
    except Exception as exc:
        record.update(error_type=type(exc).__name__)
    return record

def payload(left, right):
    assert type(left) is str and type(right) is str
    assert all(len(t.encode('utf8')) <= 1048576 for t in (left,right))
    raw = ascii_json(dict(experiment='E1103', role='OWNED_SIMULATION_ONLY', physical_page=3,
                          witnesses={'pypdf':left,'mupdf':right}))
    if len(raw) > 16384: raise ValueError('whole payload overflow')
    return raw

def display(raw):
    assert type(raw) is bytes and len(raw) <= 16384
    value = strict(raw)
    assert ascii_json(value) == raw
    framed = b'E1103 OWNED WHOLE WINDOW\n' + raw + b'\nEND E1103 OWNED WHOLE WINDOW\n'
    assert len(framed) <= 17408
    return framed

def validate_pair(records, name):
    assert type(records) is list and len(records) == 2
    manifest = read('data/metadata/E1103_owned_fixture_manifest_v1.json')
    for role,record in zip(ROLES, records):
        assert type(record) is dict and set(record)=={'role','input','pid','parent_pid','counters','status','text',
            'input_SHA256','context_SHA256','selected_physical_page','input_preserved','context_preserved'}
        assert record['role'] == role and record['input'] == INPUTS[name]
        assert record['status'] == 'COMPLETE'
        assert record['counters'] == dict(context_complete=True, document_callbacks=1, text_callbacks=1)
        assert record['counters']['context_complete'] is True
        assert type(record['counters']['document_callbacks']) is int and type(record['counters']['text_callbacks']) is int
        assert type(record['pid']) is int and type(record['parent_pid']) is int
        assert record['input_SHA256'] == manifest['inputs'][INPUTS[name]]
        assert record['context_SHA256']==read(INDEX)['readers'][role]['sha256']
        assert type(record['selected_physical_page']) is int
        assert record['selected_physical_page'] == 3 and record['input_preserved'] is True and record['context_preserved'] is True
        assert record['text'] == manifest['complete_expected_texts'][name+'_'+role]
        assert all(sentinel not in record['text'] for sentinel in manifest['first_two_page_sentinels'])
    return payload(records[0]['text'], records[1]['text'])

def fragment_check(parts, expected_length):
    assert type(parts) is list and parts and type(expected_length) is int and expected_length > 0
    total = len(parts); data = []
    for seq, part in enumerate(parts):
        assert set(part) == {'seq','total','hex'} and type(part['seq']) is int and type(part['total']) is int
        assert part['seq'] == seq and part['total'] == total
        assert type(part['hex']) is str and 0 < len(part['hex']) <= 4096 and len(part['hex']) % 2 == 0
        assert all(c in '0123456789abcdef' for c in part['hex'])
        data.append(bytes.fromhex(part['hex']))
    raw = b''.join(data)
    assert len(raw) == expected_length and len(raw) <= 131072
    return raw

def exact_return(value, expected):
    assert type(value) is dict and type(value.get('exit_code')) is int and value['exit_code'] == 0
    assert value.get('session_id') is None
    assert type(value.get('output')) is str and value['output'].encode('ascii') == expected
    return True
