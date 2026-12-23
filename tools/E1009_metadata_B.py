from tools.E1009_frame_B import load
from tools.E1009_certificate_B import certify
from tools.E1009_selector_B import select
def project(desc,profile):return select(certify(load(desc,profile),profile))
