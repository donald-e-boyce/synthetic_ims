"""Module for building synthetic tests

To Do:

- [ ] add `grain_params` argument to
- [ ] replace text sections with class for HKL groups; seems cleaner
- [ ] maybe make our own for synthetic imageseries
      we need pieces from each of the various component Yamls

Design
------
- create `Section` class for YAML section templates
- self.header = Section("header-tmpl.yaml")
  + self.header.yaml()
"""

from collections import namedtuple
from pathlib import Path

import numpy as np


flds = ["tag", "material", "detector", "include", "templates", "imageseries", "outputs"]
dflts = ["200x", "inputs/include", "inputs/templates", "inputs/imageseries", "outputs"]
Options = namedtuple("Options", flds, defaults=dflts)


class HexrdJob:
    """Hexrd input for synthetic data

    Parameters
    ----------
    options: Options
       options for this job
    grain_params: GrainParams
       not yet used, but will be a list of grain parameters including centroid,
       strain and orientation
    """

    def __init__(self, options):
        self.options = options

        # File locations.
        self.templates = Path(options.templates)
        self.include = Path(options.include)
        self.outputs = Path(options.outputs)

        self.material = self.options.material
        self.imageseries = Path(self.options.imageseries) / f"{self.name}.npz"
        self.config_file = Path(self.include) / f"{self.name}.yaml"

        # Fill in options dictionary.
        self.options_dict = self.options._asdict()
        self.options_dict.update(
            name=self.name,
            imageseries=self.imageseries,
            active_hkls=self.active_hkls,
            outputs=self.outputs,
        )

        # Section templates.
        self.header_tmpl = YamlSection.from_file(self.templates / "header.yaml")
        self.material_tmpl = YamlSection.from_file(self.templates / "material.yaml")
        self.instrument_tmpl = YamlSection.from_file(self.templates / "instrument.yaml")
        self.imageseries_tmpl = YamlSection.from_file(
            self.templates / "image_series.yaml"
        )
        self.find_ori_tmpl = YamlSection.from_file(
            self.templates / "find-orientations.yaml"
        )
        self.fit_grains_tmpl = YamlSection.from_file(self.templates / "fit-grains.yaml")

    @property
    def name(self):
        """Options dictionary"""
        matl, tag = self.options.material, self.options.tag
        return "-".join((matl, tag))

    @property
    def active_hkls(self):
        d = {"ruby": _ruby_hkls, "CeO2": _ceo2_hkls}
        return d[self.material]

    @property
    def yaml_sections(self):
        return [
            self.header_tmpl,
            self.material_tmpl,
            self.imageseries_tmpl,
            self.instrument_tmpl,
            self.find_ori_tmpl,
            self.fit_grains_tmpl
        ]

    def write_yaml(self, overwrite=False):
        fname = Path(self.config_file)
        if fname.exists() and not overwrite:
            raise FileExistsError(
                f"YAML config file '{fname}' already exists. "\
                "Use overwrite=True to overwrite."
            )
        fname.parent.mkdir(parents=True, exist_ok=True)
        with open(fname, "w") as f:
            for y in self.yaml_sections:
                f.write(y.format(self.options_dict))


class YamlSection:
    """Yaml sections for building full YAML

    Parameters
    ----------
    tmpl: str
       a format string template for the YAML section
    """

    def __init__(self, tmpl):
        self.tmpl = tmpl

    @classmethod
    def from_file(cls, tf):
        """Create instance from template file"""
        return cls(Path(tf).read_text())

    def format(self, d):
        """Format template string with dictionary"""
        return self.tmpl.format(**d)


# Below are some text sections.

_ruby_hkls = """
      - [0, 1, 2]
      - [1, 0, 4]
      - [1, 1, 0]
      - [1, 1, 3]
      - [0, 2, 4]
      - [1, 1, 6]

"""

_ceo2_hkls = """
      - [1, 1, 1]
      - [2, 0, 0]
      - [2, 2, 0]

"""
