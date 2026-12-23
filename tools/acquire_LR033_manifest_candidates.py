"""Two single public requests; preserve returned bodies, capped prefixes and errors."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from datetime import datetime, timezone
import sys, time, json
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha

amend = load('data/metadata/LR033_two_document_amendment_v2.json')
for p,h in amend['bindings'].items():
    assert sha(p) == h, p
out = Path('literature/raw/LR033'); out.mkdir(parents=True, exist_ok=True)
for index, identifier in enumerate(('bsb00013084','bsb00015141'), 1):
    target = out / (identifier+'_manifest.body')
    receipt = out / ('ordinary_request'+str(index)+'.json')
    assert not target.exists() and not receipt.exists()
    url = 'https://api.digitale-sammlungen.de/iiif/presentation/v2/'+identifier+'/manifest'
    start = time.perf_counter()
    r = dict(request_index=index, identifier=identifier, requested_url=url, endpoint_observed_in_search=index==1, endpoint_constructed_from_observed_provider_pattern=index==2, started_utc=datetime.now(timezone.utc).isoformat(), verified_TLS=True, no_retry=True, no_pixels_or_native_data=True)
    try:
        try:
            response = urlopen(Request(url, headers={'User-Agent':'VoynichAI-research/0.1'}), timeout=60)
        except HTTPError as exc:
            response = exc
        with response:
            r.update(status=response.status, headers=dict(response.headers), resolved_url=response.url)
            with target.open('xb') as f:
                remaining = amend['max_manifest_bytes']+1
                while remaining:
                    block = response.read(min(65536,remaining))
                    if not block: break
                    f.write(block); remaining -= len(block)
            r.update(path=target.as_posix(), bytes=target.stat().st_size, sha256=sha(target), entire_returned_body_within_cap=target.stat().st_size<=amend['max_manifest_bytes'])
            r['successful_manifest_candidate'] = False
            if response.status == 200 and r['entire_returned_body_within_cap']:
                try:
                    parsed = json.loads(target.read_bytes())
                    r['successful_manifest_candidate'] = isinstance(parsed,dict) and parsed.get('@type')=='sc:Manifest'
                except (ValueError, UnicodeError): pass
    except Exception as exc:
        r.update(successful_manifest_candidate=False,error_type=type(exc).__name__,error=str(exc))
        if target.exists(): r.update(path=target.as_posix(),bytes=target.stat().st_size,sha256=sha(target),retained_partial_or_unverified_body=True)
    r.update(finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start)
    dump(receipt,r)
    print({k:r.get(k) for k in ('request_index','status','bytes','successful_manifest_candidate','error')},flush=True)
