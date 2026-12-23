"""Acquire the edition pages for the Latin/French/Italian history control."""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path("literature/raw/RECURRENCE_HISTORIES")
WORKS = [
    ("la","fit","Livy","Ab urbe condita/Liber I"),
    ("la","cal","Sallust","De Catilinae coniuratione"),
    ("la","hold","Caesar","Commentarii de bello Gallico/Liber I"),
    ("la","hold","Tacitus","Historiae (Tacitus)/Liber I"),
    ("it","fit","Villani","Nuova Cronica/Libro primo"),
    ("it","cal","Compagni","Cronica delle cose occorrenti ne' tempi suoi/Cronaca di Dino Compagni/Libro I"),
    ("it","hold","Machiavelli","Istorie fiorentine/Libro primo"),
    ("it","hold","Guicciardini","Storia d'Italia/Libro I/Capitolo I"),
    ("fr","fit","Voltaire","Histoire de Charles XII/Édition Garnier/Livre 1"),
    ("fr","cal","Guizot","Histoire générale de la civilisation en Europe/01"),
    ("fr","hold","Michelet","Histoire de France (Jules Michelet)/édition 1880/Tome 1/Livre 1/Chapitre 1"),
    ("fr","hold","Thiers","Histoire de la Révolution française (Thiers)/Chapitre I"),
]


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    receipts = []
    for lang,role,author,title in WORKS:
        url = f"https://{lang}.wikisource.org/wiki/"+quote(title.replace(" ","_"))
        path = ROOT/(author+".html")
        if not path.exists():
            req = Request(url,headers={"User-Agent":"VoynichAI historical text research/1.0"})
            path.write_bytes(urlopen(req,timeout=30).read())
        raw = path.read_bytes()
        rev = re.search(rb'"wgRevisionId"\s*:\s*(\d+)',raw)
        licenses = sorted(set(u.decode() for u in re.findall(rb'https?://creativecommons\.org/licenses/by-sa/[\d.]+/',raw)))
        if not rev or not licenses:
            raise ValueError(f"Missing revision or licence for {author}")
        receipts.append(dict(author=author,language=lang,partition=role,work=title,url=url,
            revision=int(rev[1]),licences=licenses,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        print(author,len(raw),int(rev[1]),flush=True)
    (ROOT/"receipt.json").write_text(json.dumps(receipts,indent=2,ensure_ascii=False),encoding="utf-8")
