"""Join the selected figure alone to its printed page, chapter and Getty custody record."""
import json
from pathlib import Path
from PIL import Image, ImageDraw
from tools.herbal_control_opportunity import NS, ET, file_checked, flattened
from tools.phase1_six_plants import HOME, keep


def main():
    selected = json.loads((HOME / "mask_audit.json").read_bytes())
    by_page = {str(r["printed"]):r["scan"] for r in selected}
    bridge = json.loads((HOME / "crop_bridge.json").read_bytes())
    tree = ET.fromstring(file_checked("gerard_A01622.xml",
        "cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    figures = {}
    page = None
    for node in tree.iter():
        if node.tag == NS+"pb":
            page = node.get("n")
        elif node.tag == NS+"figure" and page in by_page:
            figures[node] = page
    rows = []
    for book in tree.iterfind(".//"+NS+"div[@type='book']"):
        for chapter in book.iterfind(NS+"div[@type='chapter']"):
            entries = chapter.findall(".//"+NS+"figure")
            if len(entries) != 1 or entries[0] not in figures:
                continue
            fig = entries[0]
            page = figures[fig]
            rows.append(dict(scan=by_page[page], page=page, book=book.get("n"),
                             chapter=chapter.get("n"), chapter_heading=flattened(chapter.find(NS+"head")),
                             figure_heading=flattened(fig.find(NS+"head"))))
    assert len(rows) == 12 and {r["page"] for r in rows} == by_page.keys()
    keep(HOME / "ownership.json", (json.dumps(rows, indent=2, sort_keys=True)+"\n").encode())
    sheet = Image.new("RGB",(864,680),"#ddd")
    for i, row in enumerate(selected):
        card = Image.open(HOME / "masked_v2" / bridge[str(row["scan"])])
        card.thumbnail((211,199))
        point = (i%4*216,i//4*225)
        sheet.paste(card,point)
        ImageDraw.Draw(sheet).text((point[0]+4,point[1]+200),str(row["scan"]),fill="black")
    sheet.save(Path("tmp")/"six_v2_review.jpg")


if __name__ == "__main__":
    main()
