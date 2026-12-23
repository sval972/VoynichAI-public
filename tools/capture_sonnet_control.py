"""One bounded no-redirect public-domain control delivery; never display source text."""
from pathlib import Path
import hashlib
import json
import sys
import urllib.request

URL = "https://www.gutenberg.org/cache/epub/1041/pg1041.txt"
BASE = Path("literature/raw/E2341")
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def run(attempt):
    assert attempt in ("ordinary","authorized")
    BASE.mkdir(parents=True, exist_ok=True)
    receipt = BASE/(attempt+"_receipt.json")
    assert not receipt.exists() and not (BASE/"ebook.txt").exists()
    result = dict(url=URL,attempt=attempt)
    try:
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(URL,timeout=30) as r:
            result.update(status=r.status, final_url=r.geturl(), content_type=r.headers.get("Content-Type"))
            assert r.status==200 and r.geturl()==URL
            body = r.read(400*1024+1)
            assert len(body)<=400*1024
        with (BASE/"ebook.txt").open("xb") as out:
            out.write(body)
        result.update(bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
    except Exception as exc:
        result.update(error=type(exc).__name__,message=str(exc))
        raise
    finally:
        with receipt.open("x",encoding="utf8") as out:
            json.dump(result,out,indent=2)
        print(result)


if __name__=="__main__":
    run(sys.argv[1])
