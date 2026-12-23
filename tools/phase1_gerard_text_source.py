"""Custody-side projection: expose passages only from explicitly allowed chapters."""
from collections import Counter
import json
import re
from tools.herbal_control_opportunity import NS,ET,file_checked,flattened,paragraph


def project(allowed_prints):
    tree=ET.fromstring(file_checked("gerard_A01622.xml","cb6659693f7faa1e36f22c564dddda1cf09b73beee2bf10993c4d3206bf6afc2"))
    index=json.loads(file_checked("gerard_getty_page_numbers.json","bd5f70160dfdbdf34dd70a10920dfb82e74ff7a289ea852835a095e55f2b39a8"))
    occurrences=Counter(str(r["pageNumber"]) for r in index["pages"])
    figure_page={}
    current=""
    for n in tree.iter():
        if n.tag==NS+"pb":current=n.get("n","")
        elif n.tag==NS+"figure":figure_page[n]=current
    titles=set(); result={}; eligible=0
    for b in tree.iterfind(".//"+NS+"div[@type='book']"):
        for c in b.iterfind(NS+"div[@type='chapter']"):
            fs=c.findall(".//"+NS+"figure")
            if len(fs)!=1 or fs[0].find(".//"+NS+"pb") is not None:continue
            page=figure_page[fs[0]]
            if not page.isdecimal() or occurrences[page]!=1:continue
            ds=[]; rs=[]
            for div in c.findall(NS+"div"):
                if div.get("type")!="characteristic":continue
                label=flattened(div.find(NS+"head")).casefold()
                if "description" in label:
                    ds.extend(p for p in div.findall(NS+"p") if paragraph(p).strip())
                if "vertue" in label:rs.extend(div.findall(NS+"p"))
            if len(ds)!=1:continue
            # All-chapter admission uses only the previous 44-token threshold. No
            # unselected occurrence, word identity, passage or new outcome leaves custody.
            if min(sum(1 for _ in re.finditer("[a-z]+",paragraph(ds[0]).lower())),
                   sum(sum(1 for _ in re.finditer("[a-z]+",paragraph(p).lower())) for p in rs))<44:continue
            eligible+=1
            for node in (c,fs[0]):
                titles.update(re.findall("[a-z]+",flattened(node.find(NS+"head")).lower()))
            if int(page) in allowed_prints:
                assert int(page) not in result
                result[int(page)]=[re.findall("[a-z]+",t.lower()) for t in
                                  (paragraph(ds[0])," ".join(paragraph(p) for p in rs))]
    assert eligible==113 and len(titles)==529 and set(result)==allowed_prints
    return result,titles


if __name__=="__main__":
    docs,titles=project({38,1006,1558})
    for p,(desc,_) in docs.items():
        print(p," ".join(desc[:125]))
