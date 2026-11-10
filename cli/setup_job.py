"""Set up hexrd job"""

import sys
import argparse
import importlib
import importlib.util
import subprocess
from pathlib import Path

# Ensure repository root and inputs directories are in sys.path
HERE = Path(__file__).resolve().parent
PROJ_ROOT = HERE.parent
for pth in (str(PROJ_ROOT), str(PROJ_ROOT / "inputs")):
    if pth not in sys.path:
        sys.path.insert(0, pth)

from hexrd.core import config

from utils.synthetic_imageseries import SyntheticImageSeries
from utils.hexrd_job import HexrdJob
from utils import JobInputs


def _load_module_from_file(path: Path):
    path = path.resolve()
    module_name = path.stem
    parent_dir = str(path.parent)
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)

    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module specification from file: {path}")

    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_job_data(specifier: str | Path):
    """Load job data module from a module name or file path."""
    p = Path(specifier)

    if p.is_file():
        return _load_module_from_file(p)
    if (Path("inputs") / p).is_file():
        return _load_module_from_file(Path("inputs") / p)
    if (PROJ_ROOT / p).is_file():
        return _load_module_from_file(PROJ_ROOT / p)
    if (PROJ_ROOT / "inputs" / p).is_file():
        return _load_module_from_file(PROJ_ROOT / "inputs" / p)
    if p.suffix == ".py":
        raise FileNotFoundError(f"Job data file not found: {specifier}")

    mod_name = str(specifier)
    if mod_name.endswith(".py"):
        mod_name = mod_name[:-3]

    try:
        return importlib.import_module(mod_name)
    except ModuleNotFoundError:
        if not mod_name.startswith("jobs."):
            return importlib.import_module(f"jobs.{mod_name}")
        raise


def run_hexrd(cfg):
    """Run hexrd fit-grains"""
    cmd = ["hexrd", "fit-grains",  cfg]
    print(50 * "=" + " Running command: ", cmd)
    subprocess.run(cmd)


def main(args):
    """Set up imageseries and hexrd job

    args - namespace from argparser
       program argument
    """
    ERR_JD = f"Module '{args.job_data}' must define 'jobs' or ('hexrd_options' / 'opts')"
    ERR_GP = f"Module '{args.job_data}' must define 'jobs' or ('grain_params' / 'grains')"
    job_data_module = load_job_data(args.job_data)

    if hasattr(job_data_module, "jobs"):
        jobs = job_data_module.jobs
    else:
        # Fallback to single job format
        opts = getattr(
            job_data_module, "hexrd_options", getattr(job_data_module, "opts", None)
        )
        if opts is None:
            raise AttributeError(ERR_JD)

        grain_params = getattr(
            job_data_module, "grain_params", getattr(job_data_module, "grains", None)
        )
        if grain_params is None:
            raise AttributeError(ERR_GP)

        jobs = [JobInputs(opts, grain_params)]

    for job in jobs:
        opts = getattr(
            job,
            "options",
            getattr(job, "opts", job[0] if isinstance(job, (tuple, list)) else None),
        )
        grain_params = getattr(
            job,
            "grains",
            getattr(
                job,
                "grain_params",
                job[1] if isinstance(job, (tuple, list)) and len(job) > 1 else None,
            ),
        )

        # First set up the config file.
        hjob = HexrdJob(opts)
        print(f"\n ==================== New Job\n{hjob.name=}, \n{hjob.imageseries=}")

        hjob.write_yaml(overwrite=args.overwrite)

        # Now generate the imageseries if needed.
        cfg = config.open(hjob.config_file)[0]

        sims = SyntheticImageSeries(cfg.material, cfg.instrument.hedm)
        sims.write_imageseries(grain_params, hjob.imageseries)

        # Now run hexrd.
        run_hexrd(hjob.config_file)


    print("All Done!")


def argparser(*args):

    p = argparse.ArgumentParser(description="set hexrd job with synthetic imageseries")
    p.add_argument(
        "-f",
        "--force",
        dest="overwrite",
        action="store_true",
        help="overwrite existing job YAML file",
    )
    p.add_argument(
        "-m",
        "--module",
        dest="job_data",
        default="jobs.job_data",
        metavar="MODULE_OR_FILE",
        help="job data module name or python file (default: %(default)s)",
    )

    return p


if __name__ == "__main__":
    p = argparser(*sys.argv)
    args = p.parse_args()
    main(args)
