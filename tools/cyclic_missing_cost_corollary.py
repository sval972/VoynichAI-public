"""Read only released permissive duals, their audit records and published length counts."""
from fractions import Fraction
from hashlib import sha256
from math import ceil, floor
from pathlib import Path
import json

ROOT = Path("results/E2400")
PINS = {
    "raw": "f8b55da5cb3aacccfcec29b63f538d94fde0cc2e7c31760040da267b4d6d790b",
    "compound": "2cf504901ac49f5a9b03bad3be6bf479838de83ce61e984d7db877d96bf8d91f",
}


def result(mode, census, index):
    name = mode + "_permissive"
    directory = ROOT / "cost_run"
    audit = json.loads((directory / name / "verified.json").read_bytes())
    for folder in (name, "replay_" + name):
        raw = (directory / folder / "lower.json").read_bytes()
        pin = sha256(raw).hexdigest()
        assert pin == PINS[mode] == index["panels"][name]["lower_certificate_sha256"]
        assert pin == audit["verified_sha256"]["lower"]
    cert = json.loads(raw)
    assert cert["binding"] == audit["binding"]
    prices = sum(cert["prices"])
    scale, multiplier = cert["scale"], cert["u"]
    panels = census["panels"]
    n = audit["n"]
    omitted = {}
    for witness in ("IT", "ZL"):
        joint = panels[f"joint/{witness}/{mode}"]
        full = panels[f"witness/{witness}/{mode}"]
        assert joint["occurrences"] == n
        omitted[witness] = full["occurrences"] - n
        ranks = full["words"] - joint["words"]
        assert ranks == 253
    omitted["mixture_upper"] = sum(omitted.values()) - ranks

    def row(hidden):
        target = max(0, (n + hidden + 1) // 2 - hidden)
        lower = max(0, -((prices - multiplier * target) // scale))
        budget = (n + hidden) // 10
        return dict(U=hidden, target=target, lower=lower, budget=budget, excludes=lower > budget)

    assert row(0)["lower"] == cert["lower"] == audit["lower"]
    lo, hi = 0, n
    assert row(lo)["excludes"] and not row(hi)["excludes"]
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if row(mid)["excludes"]:
            lo = mid
        else:
            hi = mid
    # Separate replay. Enumerate every integer, deriving exclusion by testing
    # feasibility directly at the largest allowed integer cost, without a ceiling.
    last = None
    for hidden in range(n + 1):
        t = max(0, ceil(Fraction(n - hidden, 2)))
        b = floor(Fraction(n + hidden, 10))
        gap = multiplier * t - prices
        excluded = scale * b < gap
        r = row(hidden)
        assert (r["target"], r["budget"], r["lower"], r["excludes"]) == (
            t, b, max(0, ceil(Fraction(gap, scale))), excluded)
        if excluded:
            last = hidden
    assert last == lo
    return dict(N=n, scale=scale, multiplier=multiplier, prices=prices, pin=pin,
                readings={k:row(u) for k,u in omitted.items()}, last=row(lo), next=row(hi))


if __name__ == "__main__":
    census = json.loads(Path("results/feasibility/cycle_capacity_census.json").read_bytes())
    index = json.loads((ROOT / "certificate_index.json").read_bytes())
    print(json.dumps({m: result(m,census,index) for m in PINS}, indent=2))
