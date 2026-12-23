import re, unicodedata
LANG = "{http://www.w3.org/XML/1998/namespace}lang"
WRAPPERS = {"div","div1","div2","div3","div4","body","text"}
INLINE = {"seg","hi","name","persName","placeName","rs","num","w","emph"}
LAYOUT = {"lb","pb","cb","milestone"}
PAIRS = {"[":"]","{":"}","⟨":"⟩","«":"»","“":"”","„":"“",'"':'"',"†":"†"}
TRANSPARENT_ATTRS = {"n","type","subtype",LANG,"lang","rend","key","ref","unit","ed",
                     "{http://www.w3.org/XML/1998/namespace}id"}


def tag(e):
    return e.tag.rsplit("}",1)[-1]


def excluded(e):
    lang = e.get(LANG,e.get("lang","la")).lower()
    return (lang not in {"la","lat","latin"} or "cert" in e.attrib or
            e.get("type","").lower() in {"supplied","unclear","editorial","conjecture","quotation","foreign"})


def normalize(s):
    return re.sub("[^a-z]","",unicodedata.normalize("NFKD",s.lower().replace("œ","oe").replace("æ","ae")))


