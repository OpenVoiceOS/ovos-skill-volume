"""The home screen shows each example of skill.json as a sentence to say."""
import json
from pathlib import Path

import pytest

SKILL_JSONS = sorted((Path(__file__).parents[2] / "locale").glob("*/skill.json"))


@pytest.mark.parametrize("path", SKILL_JSONS, ids=lambda path: path.parent.name)
def test_examples_are_sentences(path):
    examples = json.loads(path.read_text(encoding="utf-8"))["examples"]
    assert examples
    assert [e for e in examples if not e.strip() or e.startswith("[")] == []
