"""Replay the recorded technical audit without displaying manuscript pixels."""

import hashlib
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/E1274'
ROLES = ('common_cut', 'common_noncut', 'candidate')


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    projection = load(OUT / 'projection.json')
    assessment = load(OUT / 'visual_assessment.json')
    audit = load(OUT / 'audit.json')
    closure = load(ROOT / 'data/metadata/E1274_exposure_and_closure.json')
    assert all(sha(ROOT / p) == digest for p, digest in closure['outputs'].items())
    for page, case in assessment['pages'].items():
        source = load(OUT / f'{page}_request.json')
        assert source['request'] == 1 and source['url'] == source['resolved_url']
        assert sha(ROOT / source['path']) == source['sha256']
        assert sha(ROOT / source['navigation']) == source['navigation_sha256']
        with Image.open(ROOT / source['path']) as original:
            original_pixels = original.load()
            for slot in (1, 2):
                crop = load(OUT / f'{page}_crop_{slot}.json')
                assert crop['source_sha256'] == source['sha256']
                assert sha(ROOT / crop['path']) == crop['sha256']
                x0, y0, x1, y1 = crop['box']
                with Image.open(ROOT / crop['path']) as stored:
                    assert stored.size == (x1-x0, y1-y0)
                    pixels = stored.load()
                    assert all(pixels[x, y] == original_pixels[x0+x, y0+y]
                               for y in range(stored.height) for x in range(stored.width))
        row = projection[page]
        assert [case[k]['index'] for k in ROLES] == [row['common_cut'], row['common_noncut'], row['gap']]
        left, right = row['witnesses']
        assert left['glyphs'] == right['glyphs'] and set(left['cuts']) ^ set(right['cuts']) == {row['gap']}
        gaps = {k: case[k]['right_x'][0]-case[k]['left_x'][1] if case[k]['left_x'] is not None else None
                for k in ROLES}
        assert gaps == audit['pages'][page]['gaps_px']
        if gaps['common_noncut'] is not None:
            lower = (3*gaps['common_noncut']+gaps['common_cut'])/4
            assert lower == audit['pages'][page]['nominal_lower_quarter']
            assert lower-gaps['candidate'] == audit['pages'][page]['nominal_gap_margin']
    print('Technical records match. Visual judgments remain the original observer estimates.')


if __name__ == '__main__':
    main()
