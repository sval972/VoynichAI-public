"""Exercise source and original-fit guards with the full invented archive."""
from copy import deepcopy
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2219 as run


def rejects(function):
    try:
        function()
    except AssertionError:
        return
    raise AssertionError("Expected guard did not reject")


def main():
    started = time.monotonic()
    archive = run.read_archive(run.OWNED_SOURCE, run.OWNED_SHA, 16*1024**2)
    frames, alphabet = run.projected(archive, True)
    guards = 0
    changes = [
        dict(source_role="PROTECTED_OR_WRONG_ROLE"),
        dict(protected_access=True),
        dict(first_source_words_omitted=False),
        dict(original_case_Unicode_marks_internal_space_encoding_preserved=False),
        dict(alphabet=archive["alphabet"][:-1])]
    for change in changes:
        rejects(lambda:run.projected(dict(archive, **change), True))
        guards += 1
    wide = deepcopy(archive)
    first_page = next(iter(wide["frames"]))
    wide["frames"][first_page][0]["words"][0][0] += "a"*513
    rejects(lambda:run.projected(wide, True))
    guards += 1
    wrong_fold = deepcopy(archive)
    wrong_fold["frames"][first_page][0]["fold"] = 6
    rejects(lambda:run.projected(wrong_fold, True))
    guards += 1
    rejects(lambda:run.read_archive(run.OWNED_SOURCE, "0"*64))
    guards += 1
    old = archive["fits"]["0"]
    form = old["forms"]["facs"]
    info = dict(train=old["train"],held=old["held"],reserve=old["reserve"],
        original_input_sha256=form["input_sha256"],stock_sha256=form["stock_sha256"],
        stock_size=form["stock_size"],original_symbols=form["symbols"],records=form["records"])
    run.check_original_fit(info,old,"facs")
    fit_guards = 0
    for key in ("train","held","reserve","original_input_sha256","stock_sha256",
                "stock_size","original_symbols","records"):
        value = info[key]
        changed = (value+1 if isinstance(value,int) else "wrong" if isinstance(value,str) else value+["wrong"])
        rejects(lambda:run.check_original_fit(dict(info,**{key:changed}),old,"facs"))
        fit_guards += 1
    proof = dict(status="PASS",seconds=time.monotonic()-started,source_guards=guards,
        original_fit_guards=fit_guards,invented_records=sum(len(rows) for rows in frames.values()),
        invented_paired_words=sum(len(row["words"]) for rows in frames.values() for row in rows),
        invented_alphabet=len(alphabet),actual_payload_reads=0,protected_payload_reads=0)
    run.write(run.OUT+"/preparation/guards/qualification.json",proof)
    print(proof)


if __name__=="__main__":
    main()
