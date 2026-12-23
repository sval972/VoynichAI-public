from tools.E1009_frame_A import load
from tools.E1009_certificate_A import certify
from tools.E1009_selector_A import select
def project(desc,profile):return select(certify(load(desc,profile),profile))
