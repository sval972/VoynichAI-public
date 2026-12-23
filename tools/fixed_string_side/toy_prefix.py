"""Finite invented byte-prefix examples only. No files or arguments."""
import json
from hashlib import sha256


def run():
    def head(number):
        return dict(source_id="toy", source_sha256="a"*64, alphabet="fake",
                    format_version="2", page="mock", folio_group="mock",
                    split="test", locus_number=int(number), locus_id="mock."+number)

    def dump(obj):
        return json.dumps(obj, ensure_ascii=False).encode()

    def row(fields, who):
        return dump(dict(**fields, locator="?", locus_type="ZZ",
                         transcriber=who, payload="é\n")) + b"\r\n"

    h = head("007")
    prefix = dump(h)[:-1] + b", "
    original = row(h, "a")

    def hits(*extra):
        # Only these two invented commitments are compared.
        rows = (original,) + extra
        return (sum(sha256(r[:len(prefix)]).digest() == sha256(prefix).digest()
                    for r in rows),
                sum(sha256(r).digest() == sha256(original).digest() for r in rows))

    assert hits() == (1, 1)
    assert hits(row(h, "b")) == (2, 1)
    assert hits(original) == (2, 2)
    assert hits(row(h, "a").replace(b"payload", b"different")) == (2, 1)
    assert hits(row(head("0070"), "b")) == (1, 1)
    # Same integer, different exact locator.
    assert head("7")["locus_number"] == h["locus_number"]
    assert hits(row(head("7"), "b")) == (1, 1)
    # Counterexamples outside the trusted builder image.
    for bad in (dict(h, locus_number="007"), dict(h, page="different"),
                dict(h, split="changed"), dict(reversed(list(h.items())))):
        assert bad["locus_id"] == h["locus_id"]
        assert hits(row(bad, "b")) == (1, 1)
    print("PASS invented exact-key, padded aliases and invalid-prefix counterexamples")


if __name__ == "__main__":
    run()
