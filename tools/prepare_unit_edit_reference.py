"""One frozen intake of the committed source-specific conversion-rule dictionary."""
from copy import deepcopy
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
import ctypes,json,os,re,string,subprocess,sys,time

ROOT=Path(__file__).resolve().parents[1]
SOURCE="results/E008/v1/mapping_inventory.json"
EXPECTED="bb91fd7b68e1042eda554b7802ffbda08fd7bea5cab95c06729bee2e1455a746"
OUT=ROOT/"results/preparation/20261119_unit_edit_reference"
REG=ROOT/"data/metadata/20261119_UNIT_EDIT_REFERENCE_registration.json"
CODE="tools/prepare_unit_edit_reference.py"
PROTOCOL="experiments/20261119_UNIT_EDIT_REFERENCE_PREPARATION.md"
SPEC={"ZL":("Eva-",45,242,"STA-Eva_def.bit"),"IT":("EvaT",55,59,"STA-EvaT_def.bit")}

def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"))+"\n").encode("utf8")

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(encode(value))

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def working_set():
    # Pure Windows probe used by the existing research cost tools.
    class Counters(ctypes.Structure):
        _fields_=[("cb",ctypes.c_ulong),("PageFaultCount",ctypes.c_ulong),
            *[(name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize",
                "QuotaPeakPagedPoolUsage","QuotaPeakPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
                "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]]
    result=Counters();result.cb=ctypes.sizeof(result)
    current=ctypes.windll.kernel32.GetCurrentProcess;current.restype=ctypes.c_void_p
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(current()),ctypes.byref(result),result.cb)
    return result.WorkingSetSize

def validate(inventory):
    assert set(inventory)==set(SPEC)
    palettes={}
    for view,(alphabet,scoped,total,filename) in SPEC.items():
        item=inventory[view]
        assert set(item)=={"input_alphabet","target","all_rules","scoped_rules","mapping_file","source_sha256"}
        assert item["input_alphabet"]==alphabet and item["target"]=="STA1 detailed" and item["all_rules"]==total
        assert item["mapping_file"].replace("\\","/")=="data/raw/E008_sources/"+filename
        assert re.fullmatch("[0-9a-f]{64}",item["source_sha256"])
        rows=item["scoped_rules"]
        assert isinstance(rows,list) and len(rows)==scoped
        codes=[];spellings=[];lines=[]
        for rule in rows:
            assert set(rule)=={"code","spelling","source_line"}
            assert re.fullmatch("[A-Z][1-9a-z]",rule["code"]) and re.fullmatch("[a-z]+",rule["spelling"])
            assert type(rule["source_line"]) is int and rule["source_line"]>=5
            codes.append(rule["code"]);spellings.append(rule["spelling"]);lines.append(rule["source_line"])
        assert len(set(codes))==len(set(spellings))==len(set(lines))==scoped
        palettes[view]=sorted(set(spellings)|set(string.ascii_lowercase))
    return palettes

def read_checked(path,expected,capture_path=None):
    with path.open("rb") as stream:
        assert os.fstat(stream.fileno()).st_size<=64*1024
        blob=stream.read(64*1024)
        assert len(blob)==os.fstat(stream.fileno()).st_size
    assert sha256(blob).hexdigest()==expected
    if capture_path is not None:
        with capture_path.open("xb") as stream:stream.write(blob)
    inventory=json.loads(blob)
    return inventory,len(blob),validate(inventory)

def qualify():
    folder=OUT/"owned_qualification"
    folder.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    inventory={}
    letters="123456789abcdefghijklmnopqrstuvwxyz"
    for view,(alphabet,scoped,total,filename) in SPEC.items():
        inventory[view]=dict(input_alphabet=alphabet,target="STA1 detailed",all_rules=total,
            scoped_rules=[dict(code=chr(65+j//35)+letters[j%35],spelling="a"*(j+1),source_line=j+5) for j in range(scoped)],
            mapping_file="data/raw/E008_sources/"+filename,source_sha256="a"*64)
    try:
        expected=validate(inventory)
        assert all(set(string.ascii_lowercase)<=set(p) for p in expected.values())
        path=folder/"invented_inventory.json"
        write(path,inventory)
        assert read_checked(path,digest(path))[2]==expected
        failures=[]
        wrong=deepcopy(inventory);wrong["ZL"]["input_alphabet"]="EvaT";failures.append(wrong)
        wrong=deepcopy(inventory);wrong["IT"]["scoped_rules"][1]["code"]=wrong["IT"]["scoped_rules"][0]["code"];failures.append(wrong)
        wrong=deepcopy(inventory);wrong["ZL"]["scoped_rules"][0]["spelling"]="Bad!";failures.append(wrong)
        wrong=deepcopy(inventory);wrong["IT"]["scoped_rules"].pop();failures.append(wrong)
        wrong=deepcopy(inventory);wrong["ZL"]["mapping_file"]="../../another.bit";failures.append(wrong)
        for wrong in failures:
            try:validate(wrong)
            except AssertionError:pass
            else:raise AssertionError("Malformed dictionary accepted")
        try:read_checked(path,"0"*64)
        except AssertionError:pass
        else:raise AssertionError("Wrong digest accepted")
        windows=deepcopy(inventory)
        for item in windows.values():item["mapping_file"]=item["mapping_file"].replace("/","\\")
        assert validate(windows)==expected
        result=dict(status="PASS",cases=9,wrong_digest_before_parse=True,source_specific_units=True,
            Windows_and_posix_path_identity=True,complete_fallback_alphabet=True,
            source_payload_reads=0,protected_payload_reads=0,seconds=time.monotonic()-start)
        write(folder/"qualification.json",result)
        print(json.dumps(result))
    except BaseException as error:
        write(folder/"original_failure.json",dict(error_type=type(error).__name__,error=str(error),source_payload_reads=0))
        raise

def capture(freeze):
    registration=json.loads(REG.read_text(encoding="utf8"))
    assert registration["source"]=={SOURCE:EXPECTED} and SOURCE not in registration["bindings"]
    assert all(digest(ROOT/p)==h for p,h in registration["bindings"].items())
    assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (CODE,PROTOCOL,REG.relative_to(ROOT).as_posix()):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==digest(ROOT/p)
    write(OUT/"started.json",dict(freeze_commit=freeze,source=SOURCE,expected_sha256=EXPECTED))
    start=time.monotonic();peak=working_set()
    try:
        inventory,size,palettes=read_checked(ROOT/SOURCE,EXPECTED,OUT/"captured_inventory.json")
        packet=dict(source=SOURCE,source_sha256=EXPECTED,source_bytes=size,source_inventory=inventory,
            source_inventory_semantic_sha256=sha256(encode(inventory)).hexdigest(),palettes=palettes,
            fallback_units=list(string.ascii_lowercase),all_segmentations_allowed=True,
            external_manuscript_informed_rule_palette=True,role="REFERENCE_RULE_DEFINITIONS_NOT_CORPUS")
        path=OUT/"frozen_palette.json"
        assert len(encode(packet))<=1024**2
        write(path,packet)
        captured=json.loads(path.read_text(encoding="utf8"))
        assert sha256(encode(captured["source_inventory"])).hexdigest()==captured["source_inventory_semantic_sha256"]
        assert validate(captured["source_inventory"])==captured["palettes"]
        peak=max(peak,working_set());assert peak<=128*1024**2 and time.monotonic()-start<30
        receipt=dict(status="COMPLETE",source=SOURCE,source_sha256=EXPECTED,source_bytes=size,reads=1,remaining=0,
            scope="CLOSED_DEFINITION_INTAKE",frozen_palette_sha256=digest(path),freeze_commit=freeze,
            palette_sizes={v:len(p) for v,p in palettes.items()},maximum_unit_lengths={v:max(map(len,p)) for v,p in palettes.items()},
            manuscript_corpus_reads=0,protected_reads=0,raw_rulefiles_or_network_reads=0,
            peak_working_set_bytes=peak,seconds=time.monotonic()-start)
        write(OUT/"complete.json",receipt);print(json.dumps(receipt))
    except BaseException as error:
        write(OUT/"original_failure.json",dict(error_type=type(error).__name__,error=str(error),reads=1,remaining=0,
            source=SOURCE,source_sha256=EXPECTED,source_scope="CLOSED",manuscript_corpus_reads=0))
        raise

if __name__=="__main__":
    if sys.argv[1:]==["--qualify"]:qualify()
    else:capture(sys.argv[sys.argv.index("--freeze-commit")+1])
