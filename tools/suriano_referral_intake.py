"""Collect editorial note evidence from the pinned public transcription source."""
from pathlib import Path
import hashlib
import io
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

PIN = '0f4d2ff37ed9c44e47e3bb8631e3bb3f1ae5bb62'
BASE = f'https://raw.githubusercontent.com/HuygensING/suriano/{PIN}/'
CACHE = Path('literature/raw/SURIANO_NOTES')
NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def fetch(path):
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / Path(path).name
    if not out.exists():
        out.write_bytes(urllib.request.urlopen(BASE + path, timeout=35).read())
    return out.read_bytes()

def collect():
    result = {}
    for volume in range(2, 13):
        path = f'datasource/transcriptions/docx/{volume:02d}.docx'
        blob = fetch(path)
        notes = {}
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            for fn in ('word/footnotes.xml','word/endnotes.xml'):
                if fn not in archive.namelist():
                    continue
                for note in ET.fromstring(archive.read(fn)):
                    txt = ''.join(t.text or '' for t in note.iter(NS+'t')).strip()
                    if txt:
                        notes[note.attrib[NS+'id']] = txt
        result[volume] = {'source': path, 'sha256': hashlib.sha256(blob).hexdigest(), 'count': len(notes), 'notes': notes}
    return result

if __name__ == '__main__':
    data = collect()
    Path('tmp/suriano_notes_local.json').write_text(json.dumps(data, ensure_ascii=False),encoding='utf8')
    for volume, record in data.items():
        matching = {i:s for i,s in record['notes'].items() if re.search(r'(segno|richiam|rinvio|referral|symbol|signe|symbo|asterisc|rimando|contrassegn)',s,re.I)}
        print(volume, record['count'], len(matching))
        for i, note in list(matching.items())[:3]:
            print(i, ascii(note[:450]))

