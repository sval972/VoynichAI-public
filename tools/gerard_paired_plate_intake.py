"""Count one-figure chapters with separately marked visual and therapeutic prose."""
from collections import Counter, defaultdict
import json
import re
from tools.herbal_control_opportunity import NS, ET, flattened, paragraph, file_checked


def candidates(*, include_passages=False):
    root=ET.fromstring(file_checked("gerard_A01622.xml",
                      "cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    index=json.loads(file_checked("gerard_getty_page_numbers.json",
                       "bd5f70160dfdbdf34dd70a10920dfb82e74ff7a289ea852835a095e55f2b39a8"))
    if index["identifier"]!="gri_33125012606592":
        raise ValueError("Wrong facsimile")
    scans=defaultdict(list)
    for row in index["pages"]:
        if str(row["pageNumber"]).isdigit():
            scans[int(row["pageNumber"])].append(row)
    page=None
    figure_pages={}
    for item in root.iter():
        if item.tag==NS+"pb":
            page=item.get("n","")
        elif item.tag==NS+"figure":
            figure_pages[item]=int(page) if page and page.isdecimal() else None
    joined=[]
    for book in root.iterfind(".//"+NS+"div[@type='book']"):
        for chapter in book.iterfind(NS+"div[@type='chapter']"):
            figures=chapter.findall(".//"+NS+"figure")
            if len(figures)!=1 or figures[0].find(".//"+NS+"pb") is not None:
                continue
            figure=figures[0]
            num=figure_pages[figure]
            if len(scans[num])!=1:
                continue
            sections=[(flattened(div.find(NS+"head")).casefold(),div.findall(NS+"p"))
                      for div in chapter.findall(NS+"div") if div.get("type")=="characteristic"]
            desc=[paragraph(p) for title,ps in sections if "description" in title for p in ps
                  if paragraph(p).strip()]
            remedy=[paragraph(p) for title,ps in sections if "vertue" in title for p in ps]
            if len(desc)!=1:
                continue
            tokens=lambda s:re.findall(r"[a-z]+",s.lower())
            descriptions=tokens(desc[0])
            remedies=tokens(" ".join(remedy))
            if min(len(descriptions),len(remedies))<44:
                continue
            joined.append(dict(book=book.get("n"),chapter=flattened(chapter.find(NS+"head")),
                               figure=flattened(figure.find(NS+"head")),printed=num,leaf=scans[num][0]["leafNum"],
                               page_confidence=scans[num][0].get("confidence"),
                               description=len(descriptions),remedy=len(remedies)))
            if include_passages:
                joined[-1].update(description_words=descriptions, remedy_words=remedies)
    return joined


if __name__=="__main__":
    rows=candidates()
    print("candidate chapters",len(rows),"distinct printed pages",len({r["printed"] for r in rows}))
    print("per book",dict(Counter(r["book"] for r in rows)))
    for r in rows[:4]:
        print(r)
