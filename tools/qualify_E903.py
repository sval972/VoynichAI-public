from pathlib import Path
import sys
import copy
import subprocess
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E903_contract import project as producer
from tools.E903_reference import project as reference
from tools.E896_common import read, write, local
plan = read('data/metadata/E903_tool_plan.json')
call = plan['calls'][0]
url = 'https://library.si.edu/digital-library/book/owned-volume1'
base = dict(index=0, call_args=call, started_utc='2026-10-20T00:00:00Z',
    finished_utc='2026-10-20T00:00:01Z', return_value='Owned ['+url+']', tool_raised=False)
cases = []
def case(name, mutate=None, ready=True, selected=url):
    e = copy.deepcopy(base)
    if mutate:
        mutate(e)
    results = []
    for fn in [producer, reference]:
        try:
            answer = fn(e, call)
        except (ValueError, TypeError, KeyError, UnicodeError, OverflowError):
            answer = None
        assert (answer is not None) is ready, name
        if ready:
            assert answer['selected_URL'] == selected, name
        results.append(answer)
    assert results[0] == results[1], name
    cases.append(dict(name=name, ready=ready, selected=selected if ready else None))
case('owned_locator')
case('first_order', lambda e: e.update(return_value=url+' '+url+'b'), selected=url)
case('deduplicate', lambda e: e.update(return_value=url+' '+url))
case('empty', lambda e: e.update(return_value=''), selected=None)
case('normal_error_return', lambda e: e.update(return_value='Internal Error'), selected=None)
case('raised_exception', lambda e: e.update(tool_raised=True, return_value='owned exception'), selected=None)
case('content_order', lambda e: e.update(return_value={'content':[{'type':'text','text':'Owned'}, {'type':'text','text':url}]}))
case('canonical_json', lambda e: e.update(return_value={'url':url}))
case('wrong_domain', lambda e: e.update(return_value=url.replace('library.si.edu','library.si.edu.invalid')), selected=None)
case('http', lambda e: e.update(return_value=url.replace('https:','http:')), selected=None)
case('extra_path', lambda e: e.update(return_value=url+'/more'), selected=None)
case('query_suffix', lambda e: e.update(return_value=url+'?x=1'), selected=None)
case('fragment_suffix', lambda e: e.update(return_value=url+'#x'), selected=None)
case('percent_encoded_slug', lambda e: e.update(return_value=url+'%20a'), selected=None)
case('too_long_slug', lambda e: e.update(return_value='https://library.si.edu/digital-library/book/'+'x'*151), selected=None)
case('bad_leading_slug', lambda e: e.update(return_value='https://library.si.edu/digital-library/book/-abc'), selected=None)
case('bad_prefix_boundary', lambda e: e.update(return_value='a'+url), selected=None)
case('encoded_slashes_not_repaired', lambda e: e.update(return_value=url.replace('/',r'\/')), selected=None)
case('window_remainder', lambda e: e.update(return_value='x'*8000+' '+url), selected=None)
case('cut_locator', lambda e: e.update(return_value='x'*(8000-len(url)-1)+' '+url+'rest'), selected=None)
case('complete_at_full_end', lambda e: e.update(return_value=url))
case('twentyone_occurrences', lambda e: e.update(return_value=(' '+url)*21), ready=False)
case('wrong_index', lambda e: e.update(index=1), ready=False)
case('boolean_index', lambda e: e.update(index=False), ready=False)
case('wrong_arguments', lambda e: e.update(call_args={}), ready=False)
case('wrong_exception_type', lambda e: e.update(tool_raised=1), ready=False)
case('backwards_time', lambda e: e.update(finished_utc='2026-10-19T00:00:00Z'), ready=False)
case('nonUTC_time', lambda e: e.update(finished_utc='2026-10-20T00:00:02+01:00'), ready=False)
case('return_cap', lambda e: e.update(return_value='x'*(2**21)), ready=False)
root = 'results/E903/v1/qualification'
local(root).mkdir(parents=True, exist_ok=False)
write(root+'/owned_envelope.json', base)
processes = []
for role in ['producer','reference']:
    out = root+'/'+role+'.json'
    with local(root+'/'+role+'.stdout').open('xb') as stdout, local(root+'/'+role+'.stderr').open('xb') as stderr:
        p = subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(R/'tools/E903_worker.py'),role,root+'/owned_envelope.json',out],cwd=R,stdout=stdout,stderr=stderr)
        try:
            rc = p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            p.kill(); p.wait(timeout=10); raise
    assert rc == 0 and p.poll() is not None
    processes.append(dict(role=role,pid=p.pid,returncode=rc,reaped=True))
assert read(root+'/producer.json')['projection'] == read(root+'/reference.json')['projection']
write('results/E903/v1/qualification.json',dict(status='PASS',cases=cases,
    full_fresh_process_workers=processes,owned_synthetic_only=True,network_requests=0))
print('E903 owned wrapper/window/URI fixtures and both fresh extraction commands PASS.')
