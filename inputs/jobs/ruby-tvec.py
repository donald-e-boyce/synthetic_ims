"""Ruby translations"""
import numpy as np

from utils import Options, GrainParams, JobInputs

from jobs.common import axes, detectors

matl = "ruby"
base_tag = "tvec"

def tag(det, axis, step):
    return f"{base_tag}/{det}/{axis}-{step}"


# Translate in steps of 100 um in each direction.
delta = 0.100
nsteps = 5
t0 = np.zeros(3)

jobs = []
for det in detectors:
    for axis in (0, 1, 2):
        axis_s = axes[axis]
        for i in range(1, nsteps + 1):
            tvec = t0.copy()
            tvec[axis] = i * delta
            opts = Options(tag(det, axis_s, i), matl, detector=det)
            grains = GrainParams(tvec=tvec)
            jobs.append(JobInputs(opts, grains))
