"""Invent three fixed OWNED PDF fixtures; no external document input."""
from pathlib import Path
import sys
import json
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E896_common import read, write, sha, now

spec = read('data/metadata/E1103_input_spec.json')
assert spec['actual_document_source_budget'] == 0 and not spec['REAL_SOURCE_mode_implemented']
assert spec['PDF_fixture_root'] == 'output/pdf/E1103_owned_v1'
assert spec['owned_root'] == 'results/E1103/v1/owned'
assert sys.executable.replace('\\', '/').casefold() == spec['bundled'].casefold()
root = R / spec['PDF_fixture_root']
assert not root.exists()
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from pypdf import PdfReader, PdfWriter

root.mkdir(parents=True, exist_ok=False)
with (root / '.gitattributes').open('x', encoding='ascii') as handle:
    handle.write('*.pdf -text -diff -whitespace\n')
canonical = root / 'canonical.pdf'
pages = [
    ['OWNED PAGE ONE', 'UNSELECTED SENTINEL ONE', 'END OWNED ONE.'],
    ['OWNED PAGE TWO', 'UNSELECTED SENTINEL TWO', 'END OWNED TWO.'],
    spec['canonical_page3_lines'],
]
c = canvas.Canvas(str(canonical), pagesize=letter, pageCompression=0, invariant=1)
c.setTitle('E1103 OWNED SIMULATION canonical')
for lines in pages:
    c.setFont('Helvetica', 11)
    for ordinal, line in enumerate(lines):
        c.drawString(72, 720 - 20 * ordinal, line)
    c.showPage()
c.save()
blank = root / 'blank.pdf'
c = canvas.Canvas(str(blank), pagesize=letter, pageCompression=0, invariant=1)
c.setTitle('E1103 OWNED SIMULATION blank')
for _ in range(3): c.showPage()
c.save()
writer = PdfWriter()
with canonical.open('rb') as handle:
    reader = PdfReader(handle, strict=True)
    for page in reader.pages: writer.add_page(page)
    writer.encrypt('OWNED_TEST_PASSWORD')
    with (root / 'encrypted.pdf').open('xb') as encrypted: writer.write(encrypted)
owned = R / spec['owned_root']; owned.mkdir(parents=True, exist_ok=False)
with (owned / 'corrupt.bin').open('xb') as handle:
    handle.write(b'%PDF-1.7\nE1103 OWNED INVALID CONTROL - no objects or trailer\n')
manifest = dict(utc=now(), role='OWNED_SIMULATION_ONLY', pages=3,
    inputs={path.relative_to(R).as_posix(): sha(path.relative_to(R).as_posix())
            for path in [canonical, blank, root / 'encrypted.pdf', owned / 'corrupt.bin']},
    complete_expected_texts={
        'canonical_pypdf': '\n'.join(spec['canonical_page3_lines']) + '\n',
        'canonical_mupdf': '\n'.join(spec['canonical_page3_lines']) + '\n',
        'blank_pypdf': '', 'blank_mupdf': ''},
    first_two_page_sentinels=['UNSELECTED SENTINEL ONE', 'UNSELECTED SENTINEL TWO'],
    oracles_from_registered_lines_not_reader_outputs=True,
    selected_page_text_extractions_during_authoring=0,
    external_document_or_old_environment_accesses=0)
write('data/metadata/E1103_owned_fixture_manifest_v1.json', manifest)
print('E1103 three OWNED PDFs plus corrupt binary authored; no selected-page text extraction.')
