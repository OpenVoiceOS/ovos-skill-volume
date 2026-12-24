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
    sent = [call.args[0] for call in skill.bus.emit.call_args_list
            if call.args[0].msg_type.startswith("mycroft.volume.")]
    assert [(m.msg_type, m.data) for m in sent] == [("mycroft.volume.set", {"percent": 0.5})]
