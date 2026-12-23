"""Folio 179r bottom row, coordinates fixed without the marginal decipherment."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from PIL import Image
from tools.besancon_field import ROOT, classify, tight


def main():
    src = np.asarray(Image.open(ROOT / 'besancon-179.jpg').convert('L'))
    assert src.shape == (3501, 2505)
    edges = [1640, 1719, 1770, 1827, 1889, 1934, 2002, 2040,
             2121, 2178, 2229, 2294, 2342, 2390, 2431, 2485]
    crops = []
    for a, b in zip(edges, edges[1:]):
        strips = []
        for x in range(a, b):
            y = round(2980 - .085 * (x - 1640))
            strips.append(src[y-35:y+36, x])
        crops.append((a, b-1, tight(np.stack(strips, axis=1) < 117)))
    result = dict(source_sha256=sha256((ROOT/'besancon-179.jpg').read_bytes()).hexdigest(),
                  calls=classify(crops), manual_first_three=['no','u','s'],
                  manual_first_word='nous', manual_exposure='Prior key comparison including November press chart')
    content = (json.dumps(result, indent=2) + '\n').encode()
    path = Path('results/preparation/besancon_179_calls.json')
    if path.exists():
        assert path.read_bytes() == content
    else:
        path.write_bytes(content)
    print([(r['atomic'],r['composed']) for r in result['calls']],sha256(content).hexdigest())


if __name__ == '__main__':
    main()
