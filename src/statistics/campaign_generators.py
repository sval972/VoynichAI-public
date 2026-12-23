"""Week-two mechanism adapters. All experiments supply explicit seeds and line policy."""
import hashlib
import json
import os
from pathlib import Path
import random
import re
import subprocess
import unicodedata

from src.statistics.naibbe_source_paths import encoder_env
from src.statistics.naibbe_table_audit import ACTIVE, parse_table


ROOT = Path(__file__).resolve().parents[2]
METHOD = ROOT / "data/raw/LR007_naibbe/v2_sources"
SCRIPT = dict(zip(ACTIVE,"a o y e i d l r s n t k p f q m ch sh ckh cth cph cfh g".split(), strict=True))
# Distinct signs assigned to the two documented word-final contraction marks.
MARKS = {"er":"v", "ur":"x"}


def check(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected source version: {path}")


class Naibbe:
    def __init__(self, seed):
        program = METHOD / "07_naibbe_v2.py"
        table = METHOD / "10_references__naibbe_tables.csv"
        check(program, "8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7")
        check(table, "4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec")
        self.env = encoder_env(program,random.Random(seed))
        self.mapping = {r["code"]:r["glyphs"] for r in parse_table(table.read_bytes())}
        self.tables = self.env["generate_placeholder_tables"]()
        self.env["unigram_glyphs"] = {v for k,v in self.mapping.items() if k.startswith("unigram_")}
        self.env["bigram_catalog"] = self.env["build_bigram_catalog"](self.env["ALPHABET"], self.env["TABLES"], self.mapping)

    def line(self, text):
        e = self.env
        cleaned = e["clean_line"](text)
        if set(cleaned) - set(ACTIVE):
            raise ValueError("Unmapped plaintext letter")
        words = e["encrypt_naibbe"](cleaned, self.tables, self.mapping, use_78=True)
        return e["respace_line"](" ".join(words),e["SPACE_REMOVAL_RATE"]).split()


def normalized_words(text):
    text = "".join(c for c in unicodedata.normalize("NFD",text.lower()) if not unicodedata.combining(c))
    words = re.findall(r"[^\W\d_]+",text,flags=re.UNICODE)
    words = [w.replace("j","i").replace("k","c").replace("w","uu") for w in words]
    if any(set(w)-SCRIPT.keys() for w in words):
        raise ValueError("Unmapped script input")
    return words


def script_line(text, mode, rng):
    """Two final contractions attested in AM 242 fol.; cross-language transfer is a reconstruction."""
    if mode not in {"plain","abbreviate","delete"}:
        raise ValueError(mode)
    output = []
    for word in normalized_words(text):
        signs = [SCRIPT[c] for c in word]
        if len(word)>2 and word[-2:] in MARKS and mode!="plain":
            if mode=="abbreviate":
                signs[-2:] = [MARKS[word[-2:]]]
            else:
                # Match both the loss of one sign and the loss in EVA codepoints.
                width = sum(map(len,signs[-2:])) - len(MARKS[word[-2:]])
                choices = [i for i,sign in enumerate(signs) if len(sign)==width]
                del signs[rng.choice(choices)]
        output.append("".join(signs))
    return output


def known_lines(filename):
    manifest = json.loads((ROOT/"results/E2359/admission/known_inputs.json").read_bytes())
    row, = [r for r in manifest if r["file"]==filename and r["file"].endswith(".txt")]
    path = ROOT / "data/raw/campaign_known_inputs" / filename
    check(path,row["sha256"])
    lines = path.read_text(encoding="utf-8").splitlines()
    if filename=="divina_commedia.txt":
        # The distributed example contains the poem twice. End at the first final verse.
        end = next(i for i,s in enumerate(lines) if "che move il sole e l" in s.lower())
        lines = lines[:end+1]
        lines[-1] = lines[-1].removesuffix("INFERNO")
    for number, line in enumerate(lines,1):
        if not line.strip() or re.fullmatch(r"(?:Canto\s+)?[IVXLCDM]+|\d+|Inferno|Purgatorio|Paradiso",line.strip(),re.I):
            continue
        yield number, line


def timm_layout_class(manifest,classes):
    """Adjust only the documentary page/paragraph schedule in the restricted E026 build."""
    relative="data/processed/E026/v1/primary/src/de/voynich/text/SelfCitationTextGenerator.java"
    original=ROOT/relative
    check(original,manifest["artifacts"][relative])
    source=original.read_text(encoding="utf-8")
    start=source.index("            // structure the text into pages and paragraphs")
    end=source.index("            // generate a new line",start)
    insertion="""            String roles = System.getProperty("campaign.roles");
            if (roles != null) {
                int flags = roles.charAt(i - initialLineCount) - '0';
                isParagraphInitial = (flags & 1) != 0;
                isParagraphFinal = (flags & 2) != 0;
                config.statistics.newLine();
                if ((flags & 4) != 0) config.statistics.newPage();
                else if (isParagraphFinal) config.statistics.newParagraph();
            } else {
"""
    updated=source[:start]+insertion+source[start:end]+"            }\n"+source[end:]
    digest=hashlib.sha256(updated.encode()).hexdigest()
    folder=ROOT/"data/processed/E2359/timm"/digest
    file=folder/"SelfCitationTextGenerator.java"
    stamp=folder/"class_hashes.json"
    if not stamp.exists():
        folder.mkdir(parents=True,exist_ok=True)
        file.write_bytes(updated.encode())
        compiler=next(Path(k) for k in manifest["toolchain"] if k.endswith("/javac.exe"))
        check(compiler,manifest["toolchain"][compiler.as_posix()])
        subprocess.run([str(compiler),"-encoding","UTF-8","-g:none","-proc:none","-cp",str(classes),
                        "-d",str(folder),str(file)],cwd=folder,check=True,timeout=60)
        built={p.relative_to(folder).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
               for p in folder.rglob("*.class")}
        if set(built)!={"de/voynich/text/SelfCitationTextGenerator.class",
                        "de/voynich/text/SelfCitationTextGenerator$CURRIER.class"}:
            raise ValueError("Unexpected layout overlay classes")
        stamp.write_bytes(json.dumps(built,sort_keys=True).encode())
    check(file,digest)
    built=json.loads(stamp.read_bytes())
    if {p.relative_to(folder).as_posix() for p in folder.rglob("*.class")}!=set(built):
        raise ValueError("Unverified class in layout overlay")
    for name,expected in built.items():
        check(folder/name,expected)
    return folder


def timm_lines(folder, seed, number, stock=None, roles=None,verify_overlay=False):
    """Run the inspected E026 build in an isolated project-local working directory."""
    folder = folder.resolve()
    if not folder.is_relative_to(ROOT) or number < 2:
        raise ValueError("Invalid run directory or size")
    folder.mkdir(parents=True, exist_ok=False)
    (folder/"generate").mkdir()
    build = ROOT/"results/E026/v1"
    m = json.loads((build/"manifest.json").read_bytes())
    old, = [p for p in m["processes"] if p["name"]=="primary_19"]
    cmd = old["command"][:]
    check(Path(cmd[0]),m["toolchain"][Path(cmd[0]).as_posix()])
    classes = Path(cmd[cmd.index("-cp")+1])
    expected = {ROOT/p:h for p,h in m["artifacts"].items() if p.startswith("data/processed/E026/v1/primary/classes/")}
    if not expected or set(classes.rglob("*.class")) != set(expected):
        raise ValueError("Unverified class tree")
    for path, digest in expected.items():
        check(path,digest)
    if roles is not None or verify_overlay:
        overlay=timm_layout_class(m,classes)
        cmd[cmd.index("-cp")+1]=str(overlay)+os.pathsep+str(classes)
        if roles is not None:
            if len(roles)!=number-1 or not re.fullmatch("[0-7]+",roles):
                raise ValueError("Invalid paragraph roles")
            cmd.insert(1,"-Dcampaign.roles="+roles)
    config = build/"primary_19/conf.properties"
    check(config,m["artifacts"][config.relative_to(ROOT).as_posix()])
    value = config.read_text(encoding="utf-8")
    settings = {"method.random.pseudo.seed":str(seed),"text.lines_to_create":str(number)}
    if stock is not None:
        if not stock or any(not re.fullmatch("[a-z]+",w) for w in stock):
            raise ValueError("Invalid common stock")
        settings["text.initial_line"] = " ".join(stock)
    for key, replacement in settings.items():
        value, n = re.subn("^"+re.escape(key)+"=.*$",key+"="+replacement,value,flags=re.M)
        if n!=1:
            raise ValueError(key)
    (folder/"conf.properties").write_text(value,encoding="utf-8")
    with (folder/"stdout.log").open("wb") as out, (folder/"stderr.log").open("wb") as err:
        subprocess.run(cmd,cwd=folder,stdout=out,stderr=err,check=True,timeout=60)
    lines = [s.split() for s in (folder/"generate/generated_text.txt").read_text(encoding="utf-8").splitlines()
             if s.strip() and not s.startswith("#")]
    if len(lines)!=number:
        raise ValueError("Incomplete generator output")
    return lines[1:]
