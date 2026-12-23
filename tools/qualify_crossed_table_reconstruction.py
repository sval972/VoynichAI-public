"""Reconstruct exact tables and original-width coupling on owned artifacts only."""
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import crossed_stopping_extent as core
from tools import E2200 as schema

reference = core.reference
OUT = "results/preparation/20261119_crossed_table_reconstruction"
OWNED = "results/E2212/owned/1795093999039453900"


def main():
    start = time.monotonic()
    reference.write(OUT+"/started.json", dict(actual_payload_reads=0, protected_payload_reads=0))
    try:
        receipt = reference.load(OWNED+"/producer_complete.json")
        source = OWNED+"/producer.json.gz"
        expected = receipt["outputs"][source]
        archive = reference.read_archive(source, expected)
        assert archive["source_role"] == "DERIVED_E2211_ALL_TRAIN_FRAMES"
        layout = reference.load(OWNED+"/invented_layout.json")
        frames = schema.projected(archive, layout["split"], layout["folds"], True)
        all_tables = {}
        vectors = 0
        for vi, view in enumerate(reference.VIEWS):
            components, all_tables[view] = core.reconstruct(frames[view])
            groups = sorted({row["group"] for row in frames[view]})
            group = groups[0]
            records = [row for row in frames[view] if row["group"] == group]
            fold = records[0]["fold"]
            prior, widths, stock = components[fold]
            sidecar_path = OWNED+"/generation/producer/"+view+"/"+group+".json.gz"
            sidecar = reference.read_archive(sidecar_path, receipt["outputs"][sidecar_path])
            seed = 221200000+1000000*vi
            for spelling, extent, name in ((True, False, "ERASED"), (False, True, "STOPPED")):
                for draw in range(19):
                    texts = core.draw(records, prior, widths, spelling, extent,
                                      seed+100*int(extent)+draw)
                    original = sidecar[name][draw].split("\n")
                    assert len(texts) == len(original) == len(records)
                    assert [[len(word) for word in text.split(" ")] for text in texts] == [
                        [len(word) for word in text.split(" ")] for text in original]
                    moments = reference.base.moments(records, texts, stock)
                    old = archive["views"][view]["ledger"][group]["generation"][name][draw]["moments"]
                    assert moments[:2] == old[:2]
                    vectors += len(texts)
        packed = gzip.compress(reference.files.encode(all_tables), mtime=0)
        expected_table = receipt["outputs"][OWNED+"/producer_model_tables.json.gz"]
        assert sha256(packed).hexdigest() == expected_table
        result = dict(status="PASS", seconds=time.monotonic()-start,
                      actual_payload_reads=0, protected_payload_reads=0,
                      owned_source=source, owned_source_sha256=expected,
                      identical_reconstructed_table_sha256=expected_table,
                      tables=10, exact_original_record_width_vectors=vectors,
                      original_width_coupling_models=2, source_table_body_reads=0,
                      owned_sidecar_body_reads=2)
        reference.write(OUT+"/qualification.json", result)
        print(json.dumps(result))
    except BaseException as error:
        import traceback
        reference.write(OUT+"/original_failure.json",
                        dict(type=type(error).__name__, error=str(error), traceback=traceback.format_exc(),
                             actual_payload_reads=0, protected_payload_reads=0))
        raise


if __name__ == "__main__":
    main()
