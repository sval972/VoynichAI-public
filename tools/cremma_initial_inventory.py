"""Check original and standardized ALTO text for candidate initials, without images."""
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

REV="bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4"
GROUPS=("bnf_fr_22549","bnf_fr_411-","bnf_fr_1728","pennsylvania_660",
        "pennsylvania_codex_909","vaticane_reg_lat_1616","kbr_9232")
cache=Path("tmp/cremma_source_20261128")
cache.mkdir(exist_ok=True)


def get(name,url):
    path=cache/name
    if not path.exists():
        path.write_bytes(urlopen(Request(url,headers={"User-Agent":"VoynichAI historical metadata audit"}),timeout=30).read())
    return path.read_bytes()


def main():
    tree=json.loads(get("tree.json","https://api.github.com/repos/HTR-United/cremma-medieval/git/trees/"+REV+"?recursive=1"))
    files=[x["path"] for x in tree["tree"]]
    result={}
    for group in GROUPS:
        matches=sorted(s for s in files if s.startswith("data/"+group) and s.endswith(".xml")
                       and not s.endswith(".chocomufin.xml") and s[:-4]+".chocomufin.xml" in files)
        counts={}
        for stage in ("original","normalized"):
            count=Counter()
            items=[]
            for orig in matches[:3]:
                path=orig if stage=="original" else orig[:-4]+".chocomufin.xml"
                raw=get(path.replace("/","_"),"https://raw.githubusercontent.com/HTR-United/cremma-medieval/"+REV+"/"+quote(path))
                root=ET.fromstring(raw)
                content=[s.get("CONTENT","") for s in root.findall(".//{*}String")]
                for line in content:
                    # Use printed token boundaries. Combining marks within a
                    # medieval abbreviation must never start another word.
                    for initial in re.findall(r"(?<!\S)[bvu]", line):
                        count[initial] += 1
                count["glyph_boxes"]+=len(root.findall(".//{*}Glyph"))
                count["strings"]+=len(content)
                items.append([path,hashlib.sha256(raw).hexdigest()])
            counts[stage]=dict(counts=count,files=items)
        result[group]=dict(available_page_pairs=len(matches),**counts)
        print(group,len(matches),[(s,dict(counts[s]["counts"])) for s in counts],flush=True)
    Path("literature/notes/CREMMA_INITIAL_METADATA_20261128.json").write_text(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
