"""A complete localized example must still set the requested volume."""
from pathlib import Path
from unittest.mock import Mock

from ovos_bus_client.message import Message
from ovos_skill_volume import VolumeSkill
from ovos_utils.fakebus import FakeBus


def test_french_example_sets_fifty_percent_without_an_entity():
    skill = VolumeSkill()
    skill._startup(FakeBus(), "ovos-skill-volume.openvoiceos")
    skill.bus.emit = Mock()
    skill.speak_dialog = Mock()
    skill.get_response = Mock(side_effect=AssertionError("number already supplied"))
    utterance = "mets le volume à cinquante"
    locale = Path(__file__).parents[2] / "locale/fr-FR/change_volume.intent"
    assert utterance in locale.read_text().splitlines()
    skill.handle_change_volume_intent(Message("change_volume.intent", {"utterance": utterance},
                                              {"lang": "fr-FR"}))
    sent = skill.bus.emit.call_args.args[0]
    assert sent.msg_type == "mycroft.volume.set"
    assert sent.data == {"percent": 0.5}
