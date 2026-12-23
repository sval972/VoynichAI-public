"""Pure-recipe controls on externally labelled HYPERDOC reflectance, with no native I/O."""
import hashlib
import io
import json
import zlib
from pathlib import Path
from zipfile import ZipFile

import h5py
import numpy as np
from PIL import Image


ROOT = Path("literature/raw/HYPERDOC_META")
BANDS = (450, 535, 625, 940)
RECIPES = {109:"sepia", 110:"sepia", 117:"carbon", 124:"gall", 125:"carbon",
           127:"gall", 131:"sepia", 141:"sepia"}
LABEL = {"sepia":"Sepia ink pure", "carbon":"Carbon ink pure", "gall":"Metallo-gallate ink pure"}


def scan(index, truth):
    filename = f"{index:05d}-VNIR-mock-up.h5"
    original = zlib.decompress((ROOT/(filename+".zlib")).read_bytes())
    with ZipFile(ROOT/"GT.zip") as archive:
        png = archive.read(f"GT/{index:05d}-mock-up_GT.png")
    labels = np.asarray(Image.open(io.BytesIO(png)))
    with h5py.File(io.BytesIO(original)) as h:
        info = h.attrs
        labels_by_code = dict(zip(info["GTLabels"][1], map(int,info["GTLabels"][0]), strict=True))
        wavelengths = list(info["wl"])
        indices = [wavelengths.index(b) for b in BANDS]
        reflectance = h["DataCube"][indices,:,:].transpose(2,1,0)
        assert reflectance.shape[:2] == labels.shape
        for j, code in enumerate(info["GTLabels"][0]):
            pix = reflectance[labels == int(code)]
            assert len(pix) == info["pixels_averaged"][j]
            assert np.allclose(pix.mean(axis=0), info["spectra_mean"][j,indices], atol=2e-6)
        ink = reflectance[labels == labels_by_code[LABEL[truth]]]
        blank = np.median(reflectance[labels == labels_by_code["Parchment"]], axis=0)
        q1,q3 = np.quantile(ink[:,1],[.25,.75])
        samples = {"dark":ink[ink[:,1] <= q1],"light":ink[ink[:,1] >= q3]}
        quarters = {}
        for name, subset in samples.items():
            median = np.median(subset, axis=0)
            loss = 1 - median/blank
            assert loss[1] > 0
            quarters[name] = dict(n=len(subset),median=median.tolist(),
                                  profile=(loss[[0,2,3]]/loss[1]).tolist())
        return dict(parent=str(info["parent_cube"]),recipe=truth,bytes=len(original),
                    sha256=hashlib.sha256(original).hexdigest(),mask_sha256=hashlib.sha256(png).hexdigest(),
                    ink_pixels=len(ink),parchment_median=blank.tolist(),
                    ink_median=np.median(ink,axis=0).tolist(),quarters=quarters)


def main():
    rows = {i:scan(i,t) for i,t in RECIPES.items()}
    references = {rows[i]["recipe"]:np.array(rows[i]["quarters"]["dark"]["profile"]) for i in (109,117,124)}
    for i in (125,127,131,141):
        for name, q in rows[i]["quarters"].items():
            distances = {t:float(np.linalg.norm(q["profile"]-ref)) for t,ref in references.items()}
            best = [t for t,d in distances.items() if d == min(distances.values())]
            q["nearest"] = best[0] if len(best)==1 else None
            q["distances"] = distances
    path = Path("results/exploratory/20261202_hyperdoc_parchment.json")
    result = dict(bands=BANDS,rows=rows,version=h5py.__version__,numpy=np.__version__)
    data = (json.dumps(result,indent=2)+"\n").encode()
    if path.exists():
        assert path.read_bytes()==data
    else:
        path.write_bytes(data)
    for i,d in rows.items():
        print(i,d["recipe"],[round(x,3) for x in d["ink_median"]],[(n,round(q["median"][1],3),q.get("nearest")) for n,q in d["quarters"].items()])


if __name__=="__main__":
    main()
