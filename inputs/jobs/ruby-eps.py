"""Ruby strains"""
import numpy as np

from utils import Options, GrainParams, JobInputs


matl = "ruby"
base_tag = "eps"


Z = 0.0
S = SMALL = 5.0e-3
S_1 = 1.0 + SMALL

tensors_l = [
    (S_1, 1, 1, Z, Z, Z),
    (1, S_1, 1, Z, Z, Z),
    (1, 1, S_1, Z, Z, Z),
    (1, 1, 1, S, Z, Z),
    (1, 1, 1, Z, S, Z),
    (1, 1, 1, Z, Z, S),
]
comps = ["xx", "yy", "zz", "yz", "xz", "xy"]
dets = ["200x", "1000x"]

jobs = []

for det in dets:
    for ten, comp in zip(tensors_l, comps):
        tag = f"{base_tag}/{det}/{comp}"
        opts = Options(tag, matl, detector=det)
        grains = GrainParams(vinv=ten)
        jobs.append(JobInputs(opts, grains))
