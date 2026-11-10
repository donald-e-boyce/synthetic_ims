"""Show grain values in readable format"""
import sys
import argparse
from pathlib import Path

import numpy as np

from hexrd.hedm.cli.fit_grains import GrainData


np.set_printoptions(precision=3, suppress=True)


def format_grains(gd):
    """Format grain data"""
    print(f"number of grains: {gd.num_grains}")
    for i in range(gd.num_grains):
        np.set_printoptions(precision=3, suppress=True)
        print(f"  completeness: {gd.completeness[i]:0.1%}", )
        print("centroids (mm): ", gd.centroid[i])

        np.set_printoptions(precision=1, suppress=True)
        print(" ori vec (deg): ", np.degrees(gd.expmap[i]))

        np.set_printoptions(precision=4, suppress=True)
        print("       stretch: ", gd.inv_Vs[i])


def main(args):
    """main program

    Parameters
    ----------
    args: namespace
       arguments from from argparser
    """
    # gd = GrainData.from_grains_out(args.file)
    gd = GrainData.load(args.file)
    format_grains(gd)


def argparser(*args):

    p = argparse.ArgumentParser(
        description=""
    )
    p.add_argument('file', type=str, help='grains file')

    return p


if __name__ == "__main__":
    p = argparser(*sys.argv)
    args = p.parse_args()
    main(args)
