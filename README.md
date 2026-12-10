[![Docs](https://img.shields.io/badge/Docs-brainglobe--ontology-blue)](https://brainglobe.info/documentation/brainglobe-ontology/index.html)
[![Get in Touch](https://img.shields.io/badge/Get%20in%20Touch-BrainGlobe-blue)](https://brainglobe.info/contact.html)
[![DOI](https://img.shields.io/badge/DOI-10.21105%2Fjoss.02668-green)](https://doi.org/10.21105/joss.02668)
[![License](https://img.shields.io/badge/License-BSD%203--Clause-blue.svg)](https://opensource.org/licenses/BSD-3-Clause)
[![Tests](https://github.com/brainglobe/brainglobe-ontology/actions/workflows/test_and_deploy.yml/badge.svg)](https://github.com/brainglobe/brainglobe-ontology/actions/workflows/test_and_deploy.yml)
[![Codecov](https://codecov.io/gh/brainglobe/brainglobe-ontology/graph/badge.svg)](https://codecov.io/gh/brainglobe/brainglobe-ontology)
[![Python Version](https://img.shields.io/pypi/pyversions/brainglobe-ontology.svg)](https://pypi.org/project/brainglobe-ontology)
[![PyPI](https://img.shields.io/pypi/v/brainglobe-ontology.svg)](https://pypi.org/project/brainglobe-ontology)
[![Conda](https://anaconda.org/conda-forge/brainglobe-ontology/badges/version.svg)](https://anaconda.org/conda-forge/brainglobe-ontology)
[![Downloads](https://static.pepy.tech/badge/brainglobe-ontology)](https://pepy.tech/project/brainglobe-ontology)
[![Code Style: Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/format.json)](https://github.com/astral-sh/ruff)
[![Pre-commit](https://img.shields.io/badge/pre--commit-enabled-green?logo=pre-commit&logoColor=white)](https://github.com/pre-commit/pre-commit)
[![Contributions Welcome](https://img.shields.io/badge/Contributions-Welcome-green.svg)](https://brainglobe.info/community/developers/index.html)

# brainglobe-ontology

`brainglobe-ontology` reads a brain atlas terminology (`terminology.csv`) and answers questions about its structures, using only the Python standard library.

> [!WARNING]
> This is an API skeleton for review. Most of `Ontology` raises `NotImplementedError`.

## Usage

```python
from brainglobe_ontology import Ontology

onto = Ontology.from_csv("terminology.csv")

onto["CTX"]  # by acronym
onto[688]  # by id, the value used in annotation volumes
onto.ancestors("CTX")
onto.descendants("CTX")
```

## Seeking help or contributing
We are always happy to help users of our tools, and welcome any contributions. If you would like to get in contact with us for any reason, please see the [contact page of our website](https://brainglobe.info/contact.html). To contribute to `brainglobe-ontology`, please see the [BrainGlobe developer's guide](https://brainglobe.info/community/developers).

## Citation

If you find the BrainGlobe Atlas API useful, please cite the paper in your work:

>Claudi, F., Petrucco, L., Tyson, A. L., Branco, T., Margrie, T. W. and Portugues, R. (2020). BrainGlobe Atlas API: a common interface for neuroanatomical atlases. Journal of Open Source Software, 5(54), 2668, https://doi.org/10.21105/joss.02668

**Don't forget to cite the developers of the atlas that you used!**
