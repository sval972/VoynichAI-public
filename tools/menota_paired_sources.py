"""Menota local edition adapter. Resolves no network resources."""
from pathlib import Path
from hashlib import sha256
import json,re,xml.etree.ElementTree as ET

ROOT=Path("literature/raw/menota_selection_20261125")
PINS={"AM-302-fol":"db6482895891b85e086451c52dea48dd1f1dad208ecfa37a4229e039fa50d718",
      "HolmPerg-34-4to-MLB":"178c350fd8980894012f48ec90f098ff4a9167dea55b46a44d9975d10fe04501",
      "AM-132-fol-Egils-saga":"a7d5429d814e7bdd59f19ea812adb85392e8b3b0db179bbdd8a5aac9d4108132",
      "Wolf-Aug-9-10-4to":"4fe2f9f3978ef59b7137d1e8b64d280b2e0a94e274011d9d848f78d3f68ab17c"}

def raw_xml(book):
    original=(ROOT/(book+".json")).read_bytes()
    assert sha256(original).hexdigest()==PINS[book]
    obj=json.loads(original)
    assert obj["documentId"]==book
    xml=re.sub(r"<!DOCTYPE\s+TEI\s*\[.*?\]\s*>","",obj["data"],count=1,flags=re.S)
    return re.sub(r"&([A-Za-z_][\w.:-]*);",lambda m:m[0] if m[1] in {"amp","lt","gt","apos","quot"} else "«"+m[1]+"»",xml)

def tag(node):return node.tag.rsplit("}",1)[-1]

def body(book):return next(n for n in ET.fromstring(raw_xml(book)).iter() if tag(n)=="body")
