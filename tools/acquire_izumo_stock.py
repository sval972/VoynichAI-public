"""Capture one registered GitHub ref or data-only contents response."""

import base64
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.parse import parse_qs, unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1171 import load, sha, write

OWNER_PATH = '/repos/Takashi-Izumo/Voynich'
OUT = 'results/C23_Izumo_stock'
RAW = ROOT / 'data/raw/external_methods/C23_Izumo_stock'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, 'Redirect outside frozen request', headers, fp)


def fetch(slot):
    assert re.fullmatch('[a-z][a-z0-9_]{1,30}', slot)
    reg = load(f'data/metadata/C23_Izumo_stock_{slot}_registration.json')
    assert reg['slot'] == slot and reg['one_request'] is True
    for path, digest in reg['bindings'].items():
        assert sha(path) == digest
    url = reg['url']
    parts = urlsplit(url)
    assert parts.scheme == 'https' and parts.netloc == 'api.github.com' and not parts.fragment
    if slot == 'main_ref':
        assert parts.path == OWNER_PATH + '/git/ref/heads/main' and not parts.query
    else:
        relative = reg['repository_path']
        assert re.fullmatch(r'[A-Za-z0-9_./-]+\.(?:csv|tsv|txt|json)', relative)
        assert all(element not in ('', '.', '..') for element in relative.split('/'))
        assert unquote(parts.path) == OWNER_PATH + '/contents/' + relative
        assert re.fullmatch('[0-9a-f]{40}', reg['commit'])
        assert parse_qs(parts.query, strict_parsing=True) == {'ref': [reg['commit']]}
    cap = reg['entity_cap_bytes']
    assert 1024 <= cap <= 1024**2
    RAW.mkdir(parents=True, exist_ok=True)
    write(f'{OUT}/{slot}_intent.json', dict(url=url, timeout_seconds=20, cap_bytes=cap))
    body = b''
    try:
        request = Request(url, headers={'Accept': 'application/vnd.github+json',
                                        'User-Agent': 'VoynichAI research source preservation'})
        with build_opener(NoRedirect).open(request, timeout=20) as response:
            assert response.geturl() == url and response.status == 200
            body = response.read(cap + 1)
            assert len(body) <= cap
            declared = response.headers.get('Content-Length')
            assert declared is None or int(declared) == len(body)
        original = RAW / f'{slot}_original.json'
        with original.open('xb') as stream:
            stream.write(body)
        write(f'{OUT}/{slot}_entity.json', dict(path=original.relative_to(ROOT).as_posix(),
                                                url=url, sha256=hashlib.sha256(body).hexdigest(), bytes=len(body)))
        obj = json.loads(body)
        if slot == 'main_ref':
            commit = obj['object']['sha']
            assert obj['ref'] == 'refs/heads/main' and obj['object']['type'] == 'commit'
            assert re.fullmatch('[0-9a-f]{40}', commit)
            receipt = dict(status='COMPLETE', url=url, commit=commit, one_request_used=True, remaining=0)
        else:
            assert obj['type'] == 'file' and obj['encoding'] == 'base64' and obj['path'] == relative
            payload = base64.b64decode(''.join(obj['content'].split()), validate=True)
            assert len(payload) == obj['size']
            git_blob = hashlib.sha1(f'blob {len(payload)}\0'.encode('ascii') + payload).hexdigest()
            assert git_blob == obj['sha']
            digest = hashlib.sha256(payload).hexdigest()
            if 'expected_sha256' in reg:
                assert digest == reg['expected_sha256']
            path = RAW / (slot + Path(relative).suffix)
            with path.open('xb') as stream:
                stream.write(payload)
            receipt = dict(status='COMPLETE', url=url, commit=reg['commit'], repository_path=relative,
                           path=path.relative_to(ROOT).as_posix(), sha256=digest, git_blob=git_blob,
                           bytes=len(payload), one_request_used=True, remaining=0)
        write(f'{OUT}/{slot}_complete.json', receipt)
        print(json.dumps(receipt))
    except BaseException as error:
        if body and not (RAW / f'{slot}_original.json').exists():
            with (RAW / f'{slot}_original_partial.bin').open('xb') as stream:
                stream.write(body)
        write(f'{OUT}/{slot}_original_failure.json', dict(url=url, error_type=type(error).__name__,
              message=str(error), bytes_captured=len(body), remaining=0, retry=False))
        raise


if __name__ == '__main__':
    fetch(sys.argv[1])
