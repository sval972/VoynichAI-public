"""Inspect only discovery pages and indexes of the Basel Fuchs editions."""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

FILES = Path("downloads/fuchs_basel_20261203")


def pages(book, chosen):
    for _, page in ET.iterparse(FILES / (book + ".xml")):
        if page.tag.endswith("}Page"):
            ident = int(page.get("ID")[1:])
            if ident in chosen:
                yield ident, page
            page.clear()
            if ident >= max(chosen):
                break


def lines(page):
    return [(int(line.get("VPOS")), " ".join(s.get("CONTENT") for s in line.findall("{*}String")))
            for line in page.findall(".//{*}TextLine")]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(__doc__)
    cli.add_argument("book")
    cli.add_argument("start", type=int)
    cli.add_argument("end", type=int)
    cli.add_argument("--lines", type=int, default=4)
    cli.add_argument("--find")
    args = cli.parse_args()
    for number, page in pages(args.book, range(args.start, args.end + 1)):
        values = lines(page)
        if args.find:
            import re
            values = [pair for pair in values if re.search(args.find, pair[1], re.I)]
        print(number, " | ".join(text for _, text in values[:args.lines]).encode("ascii", "backslashreplace").decode())
