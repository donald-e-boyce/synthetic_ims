"""Test orientation recovery for ruby

This sets up orientations to be rotations through 20, 30 or 40 degrees about each
coordinate axis.
"""
import numpy as np

from utils import Options, GrainParams, JobInputs

from jobs.common import axes, detectors

matl = "ruby"
base_tag = "ori"


def tag(det, axis, ang):
    return f"{base_tag}/{det}/{axis}-{ang}"


# Rotate 20, 30 and 40 degrees about each coordinate axis.

jobs = []
ori_0 = np.zeros(3)
for det in detectors:
    for ax in range(3):
        axis_s = axes[ax]
        for ang in (20, 30, 40):
            ori = ori_0.copy()
            ori[ax] = np.radians(ang)
            opts = Options(tag(det, axis_s, ang), matl, detector=det)
            grains = GrainParams(ori=ori)
            jobs.append(JobInputs(opts, grains))
