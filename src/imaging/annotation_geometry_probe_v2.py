"""Serialization-only derivative; geometry rules remain E528 v1."""
from src.corpus.bounded_geometry_literal import decode_geometry_literal
from src.imaging.annotation_geometry_probe import inspect_geometry as inspect_v1

def inspect_geometry(raw,rotation,width,height):
    try:
        decoded=decode_geometry_literal(raw);result=inspect_v1(decoded['canonical_JSON'],rotation,width,height);result['serialization_view']=decoded;return result
    except (ValueError,TypeError,SyntaxError,RecursionError,MemoryError) as error:
        return dict(status='REFUSED_SERIALIZATION',reason=type(error).__name__+': '+str(error),bbox=None,candidate_ranges=[],not_coordinate_frame_verification=True)
