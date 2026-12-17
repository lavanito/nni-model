"""The citation files: same version and title everywhere, and true numbers."""

import json
import re
from pathlib import Path

from nni_model.crosschecks import agreement_rates
from nni_model.data import EURO_MEMBERS

ROOT = Path(__file__).resolve().parent.parent
ZENODO = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
CFF = (ROOT / "CITATION.cff").read_text(encoding="utf-8")


def cff(field):
    return re.search(rf"^{field}: (.*)$", CFF, re.M).group(1)


def test_same_version_title_abstract_and_keywords():
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{ZENODO["version"]}"' in project and cff("version") == ZENODO["version"]
    assert json.loads(cff("title")) == ZENODO["title"]
    assert "".join(f"<p>{p}</p>" for p in json.loads(cff("abstract")).split("\n")) == ZENODO["description"]
    assert re.findall(r"^  - (?!family)(.*)$", CFF, re.M) == ZENODO["keywords"]


def test_numbers_in_the_abstract():
    rates = {name: (agree, total) for name, agree, total in agreement_rates()}
    text = ZENODO["description"]
    sign, level = rates["growth, same sign"], rates["level in 2021, within 0.99 log points"]
    assert f"for {sign[0]} of {sign[1]} economy-years" in text
    assert f"for only {level[0]} of {level[1]} economies" in text
    assert f"its {len(EURO_MEMBERS)} members" in text
