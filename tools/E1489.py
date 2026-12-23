"""Bounded original capture and exact-pixel rendering for the f108v panel."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1488 as selection

base = selection.base
REG, OUT = "data/metadata/E1489_registration.json", "results/E1489"
IMAGES = "data/images/E1489"
URL = "https://collections.library.yale.edu/iiif/2/1006265/full/full/0/default.jpg"
SIZE, ROI = (2649, 3706), (212, 186, 2437, 3483)
BYTE_CAP = 8*1024**2


def safe_path(relative):
    result = (ROOT/relative).resolve()
    assert result.is_relative_to(ROOT)
    return result


def valid_rect(rect, region, max_width, max_height):
    assert len(rect) == 4 and all(type(x) is int for x in rect)
    x0, y0, x1, y1 = rect
    a, b, c, d = region
    assert a <= x0 < x1 <= c and b <= y0 < y1 <= d
    assert x1-x0 <= max_width and y1-y0 <= max_height
    return tuple(rect)


def read_limited(response, path, limit, started):
    count, digest = 0, sha256()
    with path.open("xb") as handle:
        while True:
            assert time.monotonic()-started < 60, "Capture time cap"
            block = response.read(min(65536, limit-count+1))
            if not block:
                break
            handle.write(block)
            digest.update(block)
            count += len(block)
            assert count <= limit, "Original byte cap; received partial preserved"
    return count, digest.hexdigest()


def verify_freeze(commit):
    assert len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == commit
    for path in (REG, "tools/E1489.py", "experiments/E1489_F108V_CONSTRUCTION_PROTOCOL.md"):
        raw = subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)
        assert sha256(raw).hexdigest() == base.sha(path)
    reg = base.load(REG)
    assert reg["source"]["url"] == URL and tuple(reg["source"]["size"]) == SIZE and tuple(reg["region"]) == ROI
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    return reg


def rendered_path(case, kind):
    return f"{IMAGES}/{case}_{kind}.png"


def render(reg, case, kind, rect):
    if kind == "navigation":
        assert case == "PAGE" and tuple(rect) == ROI
    else:
        assert case in {c["case_id"] for c in reg["cases"]} and kind in ("context", "detail")
        valid_rect(rect, ROI, ROI[2]-ROI[0] if kind == "context" else 500, 180)
    journal_path = safe_path(f"{OUT}/view_reservations.jsonl")
    used = [json.loads(line) for line in journal_path.read_text().splitlines()] if journal_path.exists() else []
    assert len(used) < 17 and not any(r["case_id"] == case and r["kind"] == kind for r in used)
    if kind == "detail":
        assert any(r["case_id"] == case and r["kind"] == "context" for r in used)
    receipt = base.load(f"{OUT}/capture_complete.json")
    source = f"{IMAGES}/f108v_original.jpg"
    assert receipt["status"] == "CAPTURED" and base.sha(source) == receipt["sha256"]
    relative = rendered_path(case, kind)
    reservation = dict(case_id=case, kind=kind, rect=list(rect), path=relative, source_sha256=receipt["sha256"])
    with journal_path.open("a", encoding="utf8", newline="\n") as handle:
        handle.write(json.dumps(reservation, sort_keys=True)+"\n")
    with Image.open(safe_path(source)) as image:
        assert image.size == SIZE and image.format == "JPEG"
        crop = image.convert("RGB").crop(rect)
        if kind == "navigation":
            crop = crop.resize((1000, round(crop.height*1000/crop.width)), Image.Resampling.LANCZOS)
        with safe_path(relative).open("xb") as handle:
            crop.save(handle, format="PNG")
        shape = list(crop.size)
    base.write(f"{OUT}/{case}_{kind}_complete.json", reservation | dict(status="RENDERED", sha256=base.sha(relative), size=shape))
    assert sum(p.stat().st_size for p in safe_path(IMAGES).glob('*') if p.is_file()) <= 40*1024**2
    print(json.dumps(dict(path=relative, size=shape, reserved_views=len(used)+1)))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "Redirect refused under frozen source scope", headers, fp)


def capture(reg, commit):
    safe_path(IMAGES).mkdir(parents=True, exist_ok=True)
    base.write(f"{OUT}/request_started.json", dict(url=URL, freeze_commit=commit, request_budget=1, retries=0))
    started = time.monotonic()
    path = safe_path(f"{IMAGES}/f108v_original.jpg")
    metadata = dict(url=URL, freeze_commit=commit)
    try:
        request = urllib.request.Request(URL, headers={"User-Agent": "VoynichAI local research original-image study"})
        opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        with opener.open(request, timeout=30) as response:
            metadata.update(status_code=response.status, final_url=response.geturl(), headers={k:response.headers.get(k) for k in
                            ("Content-Type", "Content-Length", "ETag", "Last-Modified")})
            assert response.status == 200 and response.geturl() == URL
            content_type = response.headers.get_content_type()
            advertised = response.headers.get("Content-Length")
            assert advertised is None or int(advertised) <= BYTE_CAP
            count, digest = read_limited(response, path, BYTE_CAP, started)
            assert content_type == "image/jpeg", "Non-image original entity retained"
        with Image.open(path) as image:
            assert image.format == "JPEG" and image.size == SIZE
            image.verify()
        base.write(f"{OUT}/capture_complete.json", metadata | dict(status="CAPTURED", bytes=count, sha256=digest,
                   size=list(SIZE), source_path=f"{IMAGES}/f108v_original.jpg", seconds=time.monotonic()-started))
    except BaseException as error:
        if isinstance(error, urllib.error.HTTPError):
            error_path = safe_path(f"{IMAGES}/original_http_error.bin")
            try:
                n, h = read_limited(error, error_path, BYTE_CAP, started)
                metadata.update(error_entity_bytes=n, error_entity_sha256=h)
            except BaseException as retention_error:
                metadata["error_entity_retention_failure"] = type(retention_error).__name__
                if error_path.exists():
                    metadata.update(error_entity_partial_bytes=error_path.stat().st_size,
                                    error_entity_partial_sha256=base.sha(str(error_path.relative_to(ROOT))))
        base.write(f"{OUT}/capture_original_failure.json", metadata | dict(error_type=type(error).__name__, error=str(error),
                   partial_present=path.exists(), partial_bytes=path.stat().st_size if path.exists() else 0,
                   partial_sha256=base.sha(str(path.relative_to(ROOT))) if path.exists() else None,
                   requests_remaining=0, all_views_retired=True, no_alternate_page=True))
        raise
    render(reg, "PAGE", "navigation", ROI)


def assess_review(reg, review):
    cases = {c['case_id']: c for c in reg['cases']}
    assert set(review['cases']) == set(cases)
    for row in review['cases'].values():
        assert type(row['localized']) is bool and len(row['categories']) == 2
        assert all(c in ('C','O','M','U') for c in row['categories']) and isinstance(row['comment'],str)
    assert len(review['negative_references']) == len(reg['negative_references']) == 2
    for observed, frozen in zip(review['negative_references'],reg['negative_references'],strict=True):
        assert observed['case_id']==frozen['case_id'] and observed['side']==frozen['side'] and observed['index']==frozen['index']
        assert type(observed['localized']) is bool and observed['category'] in ('C','O','M','U')
    controls = [review['cases'][key] for key,c in cases.items() if c['arm']=='control']
    targets = [review['cases'][key] for key,c in cases.items() if c['arm']=='target']
    assert len(controls)==len(targets)==4
    control_ok = all(r['localized'] and r['categories']==['C','C'] for r in controls)
    negative_ok = all(r['localized'] and r['category']=='O' for r in review['negative_references'])
    resolved=[r for r in targets if r['localized'] and 'U' not in r['categories']]
    shared=sum(r['categories']==['C','C'] for r in resolved)
    different=sum(r['categories'][0]!=r['categories'][1] for r in resolved)
    if not control_ok or not negative_ok:outcome='UNASSESSABLE_CONTROLS'
    elif len(resolved)<3:outcome='UNASSESSABLE_TARGETS'
    elif shared>=3 and different==0:outcome='PROVISIONAL_REPEATED_OPEN_CURVES'
    elif different>=3:outcome='PROVISIONAL_CONSTRUCTION_HETEROGENEITY'
    else:outcome='UNRESOLVED'
    return dict(outcome=outcome,control_ok=control_ok,negative_ok=negative_ok,resolved_targets=len(resolved),
                open_curve_targets=shared,unequal_category_targets=different,independent_visual_judgment=False)


def technical_audit(reg):
    receipt = base.load(f"{OUT}/capture_complete.json")
    source = receipt["source_path"]
    assert receipt["status"] == "CAPTURED" and receipt["url"] == URL and receipt["sha256"] == base.sha(source)
    journal = [json.loads(line) for line in safe_path(f"{OUT}/view_reservations.jsonl").read_text().splitlines()]
    assert 1 <= len(journal) <= 17 and len({(r['case_id'],r['kind']) for r in journal}) == len(journal)
    checks = []
    with Image.open(safe_path(source)) as image:
        assert image.format == "JPEG" and image.size == SIZE
        original = image.convert("RGB")
        for row in journal:
            r = base.load(f"{OUT}/{row['case_id']}_{row['kind']}_complete.json")
            assert r["status"] == "RENDERED" and r["source_sha256"] == receipt["sha256"] and r["sha256"] == base.sha(row["path"])
            if row["kind"] == "navigation":
                assert tuple(row["rect"]) == ROI
            else:
                valid_rect(row["rect"], ROI, ROI[2]-ROI[0] if row["kind"] == "context" else 500, 180)
            expected = original.crop(row["rect"])
            if row["kind"] == "navigation":
                expected = expected.resize((1000,round(expected.height*1000/expected.width)),Image.Resampling.LANCZOS)
            with Image.open(safe_path(row["path"])) as actual:
                assert actual.mode == "RGB" and actual.size == expected.size and actual.tobytes() == expected.tobytes()
            checks.append(dict(case_id=row["case_id"], kind=row["kind"], sha256=r["sha256"], exact_pixels=True))
    review=base.load(f"{OUT}/visual_review.json")
    assessment=assess_review(reg,review)
    base.write(f"{OUT}/technical_audit.json", dict(status="TECHNICAL_AUDIT_PASS", source_sha256=receipt["sha256"],
               rendered_views=len(checks), views=checks, independent_visual_judgment=False, source_requests=1,
               review_sha256=base.sha(f"{OUT}/visual_review.json"),assessment=assessment))
    print(json.dumps(dict(status="TECHNICAL_AUDIT_PASS", rendered_views=len(checks),assessment=assessment)))


def selfcheck():
    assert valid_rect([20,20,80,60],(10,10,90,90),60,40) == (20,20,80,60)
    for rect in ([9,20,80,60],[20,9,80,60],[20,20,91,60],[20,20,80,91],[20,20,20,60],[20,20,81,60]):
        try:
            valid_rect(rect,(10,10,90,90),60,40)
        except AssertionError:
            pass
        else:
            raise AssertionError("Out-of-scope crop admitted")
    owned = safe_path('logs/E1489/owned_stream.bin');owned.parent.mkdir(parents=True,exist_ok=True)
    count,digest=read_limited(BytesIO(b'owned source bytes'),owned,64,time.monotonic())
    assert count==18 and digest==sha256(b'owned source bytes').hexdigest()
    partial=safe_path('logs/E1489/owned_capped_partial.bin')
    try:
        read_limited(BytesIO(b'abcdefghijklmnop'),partial,8,time.monotonic())
    except AssertionError:
        assert partial.read_bytes()==b'abcdefghi'
    else:
        raise AssertionError('Capture cap failed')
    synthetic=Image.new('RGB',(100,100),(17,41,83));box=(20,20,80,60)
    memory=BytesIO();synthetic.crop(box).save(memory,format='PNG');memory.seek(0)
    with Image.open(memory) as actual:assert actual.tobytes()==synthetic.crop(box).tobytes()
    return dict(rectangle_boundaries=True, one_stream_integrity=True, capped_partial_preserved=True, exact_pixel_roundtrip=True,
                method='technical RGB/stream checks only, not handwriting qualification')


if __name__ == '__main__':
    action=sys.argv[1]
    if action=='qualify':
        base.write('logs/E1489/owned_qualification.json',selfcheck());print('Owned source/rectangle/pixel checks passed')
    else:
        commit=sys.argv[sys.argv.index('--freeze-commit')+1];reg=verify_freeze(commit)
        if action=='capture':capture(reg,commit)
        elif action=='render':
            render(reg,sys.argv[2],sys.argv[3],tuple(map(int,sys.argv[4:8])))
        elif action=='audit':technical_audit(reg)
        else:raise ValueError('Unregistered action')
