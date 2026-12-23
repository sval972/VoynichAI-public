"""Compare public OCR picture bounds with the outline of three inspected woodcuts."""
import gzip
from hashlib import sha1
from html.parser import HTMLParser
import json
import re

from tools.gerard_paired_plate_intake import candidates
from tools.herbal_control_opportunity import BASE, file_checked

# Approximate rectangles measured on the sample montage before inspecting OCR boxes.
# Coordinates are fractions of the whole historical page and exclude the caption.
REFERENCE = {85: (.236, .442, .536, .777), 1049: (.342, .377, .625, .654),
             1601: (.296, .131, .550, .493)}


class PictureBounds(HTMLParser):
    def __init__(self):
        super().__init__()
        self.extent = None
        self.leaf = None
        self.pictures = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        kind = attrs.get("class")
        if kind not in {"ocr_page", "ocr_photo"}:
            return
        match = re.search(r"\bbbox (\d+) (\d+) (\d+) (\d+)", attrs["title"])
        if not match:
            raise ValueError("Expected a page-relative bounding box")
        rectangle = tuple(map(int, match.groups()))
        if kind == "ocr_page":
            if self.extent is not None or rectangle[:2] != (0, 0):
                raise ValueError("Expected a single page")
            self.extent = rectangle[2:]
            self.leaf = int(attrs["id"].removeprefix("page_"))
        elif rectangle[2] > rectangle[0] and rectangle[3] > rectangle[1]:
            self.pictures.append(rectangle)


def intersection_over_union(a, b):
    def area(box):
        return max(0, box[2]-box[0]) * max(0, box[3]-box[1])
    overlap = area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))
    return overlap / (area(a) + area(b) - overlap)


def index_layout():
    index = json.loads(gzip.decompress(file_checked("gerard_getty_hocr_index.json.gz",
                       "5bbf78db5922a0be637a3a823abdd170089d826977b0f9df49e6b8d12d2acf6c")))
    path = BASE / "gerard_getty_hocr.html"
    with path.open("rb") as stream:
        checksum = sha1()
        for block in iter(lambda: stream.read(1048576), b""):
            checksum.update(block)
        if checksum.hexdigest() != "032746f27107620484e66caa977817d0475c2830":
            raise ValueError("Historical OCR does not match its catalogue")
        for row in candidates():
            leaf = row["leaf"]
            _, _, start, stop = index[leaf]
            stream.seek(start)
            parser = PictureBounds()
            parser.feed(stream.read(stop-start).decode("utf-8"))
            parser.close()
            if parser.leaf != leaf or parser.extent is None:
                raise ValueError("Wrong OCR leaf")
            width, height = parser.extent
            boxes = [[box[0]/width, box[1]/height, box[2]/width, box[3]/height]
                     for box in parser.pictures]
            yield leaf, boxes


if __name__ == "__main__":
    layouts = dict(index_layout())
    print("Candidate pages with a positive-area picture box:", sum(bool(b) for b in layouts.values()))
    for leaf, ref in REFERENCE.items():
        overlaps = [intersection_over_union(ref, box) for box in layouts[leaf]]
        print(leaf, "picture boxes",len(overlaps),"best overlap", max(overlaps, default=0))
