"""Cache cited public editions and generate a local version receipt without publishing text."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import json

SOURCES=[
    ('hardouin-guide','https://www.manuscripts.org.uk/chd.dk/inc/cisiojan.html','CHD copyright, public reading'),
    ('hardouin-volume','https://www.manuscripts.org.uk/chd.dk/inc/perg26b.html','CHD copyright, public reading'),
    ('hardouin-days','https://www.manuscripts.org.uk/chd.dk/cals/perg26bkal.html','CHD copyright, public reading'),
    ('oxford-edition','https://doi.org/10.4000/crm.12029','public bibliographic record'),
    ('madrid-exhibit','https://www.bne.es/es/Micrositios/Exposiciones/MemoriaMoriscos/documentos/moriscos_13.pdf','public BNE exhibition catalogue'),
    ('abboud-2000','https://al-qantara.revistas.csic.es/index.php/al-qantara/article/download/416/409/408','CC BY 4.0'),
    ('ifc-edition','https://ifc.dpz.es/publicaciones/ver/id/2310','public publisher catalogue'),
    ('abboud-comparison','https://medievalistas.es/wp-content/uploads/attachments/00406.pdf','public scholarly chapter, consultation'),
]


def main():
    root=Path('cache/calendar-control')
    root.mkdir(exist_ok=True)
    manifest=[]
    for label,url,terms in SOURCES:
        record=dict(label=label,url=url,terms=terms,access_date='2026-12-04')
        try:
            with urlopen(url,timeout=15) as response:
                blob=response.read()
                receipt=dict(final_url=response.url,sha256=sha256(blob).hexdigest(),bytes=len(blob),
                             mime=response.headers.get_content_type())
            (root/(url.rsplit('/',1)[-1] if label.startswith('hardouin') else label)).write_bytes(blob)
            record.update(receipt)
        except OSError as error:
            record['access_error']=str(error)
        manifest.append(record)
    Path('results/preparation/calendar_tafri_sources.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
