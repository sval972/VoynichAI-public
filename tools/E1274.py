"""Lock a two-locus gap panel and acquire only its registered Yale images."""

from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.E1268 import archive, base

OUT = 'results/E1274'
CACHE = 'data/images/E1274'
CAP = 30_000_000
CASES = {
    'f24v': dict(group='f24', locus='f24v.9', extra='ZL_EVA', cut=12, span=[9, 14], oid=1006121,
                 size=[2864, 3771]),
    'f43r': dict(group='f43', locus='f43r.2', extra='IT_EVA', cut=53, span=[50, 54], oid=1006158,
                 size=[2837, 3751]),
}


def url(case):
    return f"https://collections.library.yale.edu/iiif/2/{case['oid']}/full/full/0/default.jpg"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def write(path, payload):
    dest = ROOT/path
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open('x', encoding='utf-8') as f:
        json.dump(payload, f, indent=2)
        f.write('\n')


def preflight():
    reg = base.load('data/metadata/E1274_registration.json')
    assert reg['cases'] == CASES and reg['frame_sources'] == base.SOURCES
    for p, digest in reg['bindings'].items():
        assert p.startswith(('data/metadata/', 'tools/', 'experiments/', 'tests/', 'logs/'))
        assert base.sha(p) == digest, p
    split = base.load('data/metadata/folio_split.json')
    manifest = base.load('data/metadata/yale_canvases.json')
    for page, case in CASES.items():
        matches = [c for c in manifest['canvases'] if any(page[1:] in v for v in c['label'].values())]
        assert len(matches) == 1
        canvas = matches[0]
        assert [canvas['width'], canvas['height']] == case['size']
        assert canvas['images'][0]['id'] == url(case)
        group = split[case['group']]
        assert group['split'] == 'train' and page in group['pages']
    return reg, split


def row_projection(row):
    words = [base.segment(word) for word in row['line'].split(' ')]
    assert all(words)
    sequence, cuts = [], []
    for word in words:
        sequence.extend(word)
        cuts.append(len(sequence))
    return dict(source_index=row['source_index'], fold=row['fold'], line=row['line'], glyphs=sequence, cuts=cuts[:-1])


def panel(case, left, right):
    assert left['glyphs'] == right['glyphs'] and left['fold'] == right['fold']
    cuts = set(left['cuts']), set(right['cuts'])
    common = cuts[0] & cuts[1]
    extra = tuple(sorted(c-common) for c in cuts)
    expected = ([case['cut']], []) if case['extra'] == 'ZL_EVA' else ([], [case['cut']])
    assert extra == expected
    gap = case['cut']
    anchors = sorted({0, len(left['glyphs'])} | common)
    assert [max(x for x in anchors if x < gap), min(x for x in anchors if x > gap)] == case['span']
    assert case['span'][0] > 0
    union = cuts[0] | cuts[1]
    common_noncut = [x for x in range(1, len(left['glyphs'])) if x not in union and abs(x-gap) <= 8]
    rank = lambda x: (abs(x-gap), x)
    if not common or not common_noncut:
        return dict(status='NO_CONTROLS', witnesses=[left, right])
    return dict(status='READY', witnesses=[left, right], gap=gap, common_cut=min(common, key=rank),
                common_noncut=min(common_noncut, key=rank))


def project(reg, split):
    folds = base.load('data/metadata/E005_development_folds.json')['folds']
    write(f'{OUT}/projection_started.json', dict(sources=reg['frame_sources'], utc=stamp()))
    by_view = {}
    for view in base.VIEWS:
        path = f'results/E1165/v1/{view}/frame.json.gz'
        write(f'{OUT}/{view}_frame_started.json', dict(path=path, sha256=reg['frame_sources'][path], utc=stamp()))
        rows = json.loads(archive.read_once(path, reg['frame_sources'][path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        by_view[view] = {}
        for page, case in CASES.items():
            found = [r for r in rows if r['page'] == page and r['locus'] == case['locus']]
            assert len(found) == 1 and found[0]['group'] == case['group']
            by_view[view][page] = row_projection(found[0])
    out = {page: panel(case, *(by_view[v][page] for v in base.VIEWS)) for page, case in CASES.items()}
    write(f'{OUT}/projection.json', out)
    print(json.dumps(out))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def acquire():
    projection = base.load(f'{OUT}/projection.json')
    assert all(r['status'] == 'READY' for r in projection.values())
    opener = build_opener(NoRedirect)
    (ROOT/CACHE).mkdir(parents=True, exist_ok=True)
    for page, case in CASES.items():
        path = f'{CACHE}/{page}.jpg'
        receipt = dict(page=page, url=url(case), utc=stamp(), request=1)
        write(f'{OUT}/{page}_request_started.json', receipt)
        start = time.monotonic()
        try:
            request = Request(url(case), headers={'User-Agent': 'VoynichAI-local-research/0.1'})
            try:
                response = opener.open(request, timeout=45)
            except HTTPError as error:
                response = error
            with response:
                receipt.update(http=response.code, resolved_url=response.geturl(),
                               content_type=response.headers.get('Content-Type'))
                blob = response.read(CAP+1)
            if len(blob) > CAP:
                raise ValueError('Entity exceeded 30 MB')
            with (ROOT/path).open('xb') as f:
                f.write(blob)
            receipt.update(path=path, sha256=hashlib.sha256(blob).hexdigest(), bytes=len(blob))
            assert receipt['http'] == 200 and receipt['resolved_url'] == receipt['url']
            with Image.open(io.BytesIO(blob)) as im:
                assert im.format == 'JPEG' and list(im.size) == case['size']
                im.verify()
            with Image.open(io.BytesIO(blob)) as im:
                nav = f'{CACHE}/{page}_navigation.png'
                im.resize((1100, round(im.height*1100/im.width)), Image.Resampling.LANCZOS).save(ROOT/nav)
            receipt.update(status='ACQUIRED', dimensions=case['size'], navigation=nav, navigation_sha256=base.sha(nav))
        except Exception as exc:
            receipt.update(status='FAILED', error=repr(exc))
        receipt['seconds'] = time.monotonic()-start
        write(f'{OUT}/{page}_request.json', receipt)
        print(json.dumps(receipt))


def crop(page, slot, box):
    assert page in CASES and slot in (1, 2) and len(box) == 4
    acquisition = base.load(f'{OUT}/{page}_request.json')
    assert acquisition['status'] == 'ACQUIRED'
    a, b, c, d = box
    w, h = CASES[page]['size']
    assert 0 <= a < c <= w and 0 <= b < d <= h and d-b <= 440
    out = f'{CACHE}/{page}_detail_{slot}.png'
    write(f'{OUT}/{page}_crop_{slot}_started.json', dict(box=box, path=out, source_sha256=acquisition['sha256']))
    assert base.sha(acquisition['path']) == acquisition['sha256']
    with Image.open(ROOT/acquisition['path']) as im, (ROOT/out).open('xb') as f:
        detail = im.crop(box)
        detail.save(f, format='PNG')
    with Image.open(ROOT/out) as replay:
        assert replay.tobytes() == detail.tobytes()
    write(f'{OUT}/{page}_crop_{slot}.json', dict(box=box, path=out, sha256=base.sha(out),
                                               source_sha256=acquisition['sha256'], exact_pixels=True))
    print(out)


if __name__ == '__main__':
    registration, split = preflight()
    mode, *args = sys.argv[1:]
    if mode == '--preflight':
        print('Both exact source identities and all frozen bindings qualified')
    elif mode == '--project':
        project(registration, split)
    elif mode == '--acquire':
        acquire()
    elif mode == '--crop':
        crop(args[0], int(args[1]), list(map(int, args[2:])))
    else:
        raise ValueError(mode)
