"""Closed selected-page extraction and literal signals, never a row/meaning oracle."""
from pathlib import Path
import re
WORDS=('veritas','veritates','veritatis','veritatem','veritate','veritati','veritatibus')
PATTERN=re.compile(r'(?<!\w)(60|64)[ \t]{0,16}('+('|'.join(WORDS))+r')(?!\w)',re.IGNORECASE)
def signals(text):
    return [dict(number=m.group(1),word=m.group(2),start=m.start(),end=m.end(),literal=m.group()) for m in PATTERN.finditer(text)]
def page_number(number,count):
    if type(number) is not int or type(count) is not int or count<1 or number<1 or number>count:raise ValueError('Invalid closed page selection')
    return number
def extract_selected(reader,number,count):
    page_number(number,count)
    if reader.is_encrypted or len(reader.pages)!=count:raise ValueError('Container mismatch')
    return reader.pages[number-1].extract_text() or ''
def output_path(root,relative):
    relative=Path(relative);base=(Path(root)/'results/E776/v1').resolve()
    if relative.is_absolute():raise ValueError('Relative scoped destination required')
    p=(base/relative).resolve()
    if not p.is_relative_to(base) or p==base:raise ValueError('Destination outside closed scope')
    if p.exists():raise FileExistsError('Preserve existing output')
    return p
def poppler_argv(executable,root,case):
    page_number(case['PDF_page'],case['container_pages']);source=(Path(root)/case['source']).resolve()
    if not source.is_relative_to(Path(root).resolve()):raise ValueError('Source outside project')
    return [str(executable),'-f',str(case['PDF_page']),'-l',str(case['PDF_page']),'-layout','-enc','UTF-8',str(source),'-']
