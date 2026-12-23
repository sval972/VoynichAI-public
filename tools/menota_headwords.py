"""Normalize complete Menota entity names with the locally pinned declaration list."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import re
import unicodedata


DECLARATIONS = Path(__file__).resolve().parents[1]/"data/raw/E012_sources/menota-entities.txt"
TABLE_SHA = "12e56c0474517d1bd650902fbb145671b743e02f39c30958311784a8ceabbf78"


@lru_cache(maxsize=1)
def entity_table():
    raw = DECLARATIONS.read_bytes()
    if sha256(raw).hexdigest()!=TABLE_SHA:
        raise ValueError("Menota entity declarations changed")
    source = re.sub(r"<!--.*?-->","",raw.decode("utf8"),flags=re.S)
    table = {}
    for name,definition in re.findall(r'<!ENTITY\s+(\S+)\s+"([^"]+)"\s*>',source):
        value = re.sub(r"&#x([0-9a-fA-F]+);",lambda m:chr(int(m[1],16)),definition)
        table.setdefault(name,value)  # XML uses the first declaration for a name.
    return table


def normalize(value):
    if not value:
        return None
    value = re.sub(r"«([^«»]+)»",lambda m:entity_table()[m[1]],value)
    return unicodedata.normalize("NFC",value.strip().casefold()) or None
