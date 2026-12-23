"""Replay only the sealed geometry calls and the eight exposed catchword pairs."""
from hashlib import sha256
import json

from tools.copiale_catchword_control import OUT, SOURCE


def replay():
    observed = (OUT / "margin_observations.json").read_bytes()
    if sha256(observed).hexdigest() != "2688d0d781f10cc59f3a64622905e940d60df5764c8c3915b38ad92323a0a42c":
        raise ValueError("Different opening judgments")
    pages = {row["opening"]: row["judgment"].startswith("opening and")
             for row in json.loads(observed)["rows"]}
    roster = [row for row in json.loads((OUT / "roster.json").read_bytes()) if row["use"] == "discovery"]
    if [r["mark"]["page"] for r in roster] != list(range(2, 17, 2)):
        raise ValueError("Discovery frame differs")
    with SOURCE.open("rb") as stream:
        def fields(record):
            start, end = record["interval"]
            stream.seek(start)
            data = stream.read(end - start).decode().strip().removeprefix("#").split()
            assert len(data) == record["fields"]
            return data

        for row in roster:
            start = row["opening"]["page"]
            assert start == row["mark"]["page"] + 1
            query, opening = fields(row["mark"]), fields(row["opening"])
            drop = int(pages[start])
            if drop:
                assert opening[0] == '"'
            positions = [i for i, token in enumerate(query, 1) if token != opening[i - 1 + drop]]
            yield dict(opening=start, length=len(query), literal=opening[:len(query)] == query,
                       removed=drop, remaining_differences=positions)


if __name__ == "__main__":
    print(json.dumps(list(replay()), indent=2))
