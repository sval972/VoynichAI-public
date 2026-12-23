"""Fetch only the original discovery opening pages via e-rara IIIF."""
import concurrent.futures
from pathlib import Path
import urllib.request

from fuchs_discovery_layout import FILES

PAGES = list(range(543710,543752)) + list(range(529443,529481))


def get_page(n):
    out = FILES / (str(n) + ".jpg")
    if not out.exists():
        url = f"https://www.e-rara.ch/i3f/v20/{n}/full/760,/0/default.jpg"
        data = urllib.request.urlopen(url, timeout=50).read()
        if not data.startswith(b"\xff\xd8"):
            raise ValueError(url)
        out.write_bytes(data)


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as workers:
        list(workers.map(get_page, PAGES))
