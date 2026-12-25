"""it-IT: "alzare" and "abbassare" change the volume by a step, they name no level.

Treccani, Vocabolario: "alzare il volume della radio", "abbassare la radio o
il volume della radio".
"""
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from ovos_bus_client.message import Message
from ovos_spec_tools.expansion import expand
from ovos_utils.fakebus import FakeBus

from ovos_skill_volume import VolumeSkill

IT = Path(__file__).parents[2] / "locale/it-IT"


def _lines(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _intents_with(sentence):
    """The intents that have ``sentence`` as an exact phrase."""
    vocabularies = {path.stem: _lines(path) for path in IT.glob("*.voc")}
    return [path.stem for path in sorted(IT.glob("*.intent"))
            if sentence in {phrase.lower() for line in _lines(path)
                            for phrase in expand(line, vocabularies)}]


@pytest.mark.parametrize("sentence, intent", [
    ("alza il volume", "increase_volume"),
    ("abbassa il volume", "less_volume"),
    ("alza il volume al massimo", "volume_level"),
])
def test_sentence_belongs_to_one_intent(sentence, intent):
    assert _intents_with(sentence) == [intent]


@pytest.mark.parametrize("sentence, percent", [
    ("alza il volume al massimo", 1.0),
    ("alza il volume al medio", 0.7),
    ("abbassa il volume al medio", 0.7),
])
def test_the_named_level_decides_and_not_the_verb(sentence, percent):
    skill = VolumeSkill()
    skill._startup(FakeBus(), "ovos-skill-volume.openvoiceos")
    skill.bus.emit = MagicMock()
    skill.speak_dialog = MagicMock()
    skill.handle_set_volume_level(
        Message("volume_level.intent", {"utterance": sentence}, {"lang": "it-IT"}))
    levels = [call.args[0].data["percent"] for call in skill.bus.emit.call_args_list
              if call.args[0].msg_type == "mycroft.volume.set"]
    assert levels == [percent]
