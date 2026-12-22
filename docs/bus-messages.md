# Bus messages
<!-- agent-hint
covers: which bus messages the skill sends and expects, for a person who writes or debugs a volume plugin
source: __init__.py:VolumeSkill
generated: no
verify: f=docs/bus-messages.md; diff <(sed -n '/^```text/,/^```/p' $f | grep -v '^```') <(sed -n '/^```python/,/^```/p' $f | grep -v '^```' | python - 2>/dev/null)
see: voice-commands.md
-->

The skill does not touch the sound system. It sends messages on the OpenVoiceOS bus, and a volume plugin acts on them. This page helps you write or debug such a plugin.

## Example

The script runs the skill with a fake volume plugin that always reports 50 %. It needs `ovos-skill-volume` and no sound hardware.

```python
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus
from ovos_utils.log import LOG
from ovos_skill_volume import VolumeSkill

LOG.set_level("ERROR")
SKILL_ID = "ovos-skill-volume.openvoiceos"
bus = FakeBus()
bus.on("mycroft.volume.get", lambda m: bus.emit(m.response({"percent": 0.5})))
skill = VolumeSkill(bus=bus, skill_id=SKILL_ID)

for name in ("set", "increase", "decrease", "mute", "unmute", "mute.toggle"):
    bus.on(f"mycroft.volume.{name}", lambda m: print("  ", m.msg_type, m.data))
bus.on("speak", lambda m: print("  ", "speak", m.data["meta"]["dialog"]))

for intent, sentence in [
    ("change_volume", "set the volume to 75 percent"),
    ("increase_volume", "turn up the volume"),
    ("less_volume", "lower the volume"),
    ("volume_level", "maximum volume"),
    ("volume_reset", "reset the volume"),
    ("volume_mute", "mute"),
    ("current_volume", "how loud is it"),
]:
    print(repr(sentence), "->")
    bus.emit(Message(f"{SKILL_ID}:{intent}.intent", {"utterance": sentence}))
```

```text
'set the volume to 75 percent' ->
   speak volume_set_percent
   mycroft.volume.set {'percent': 0.75}
'turn up the volume' ->
   mycroft.volume.increase {'percent': 0.1}
   speak volume_set_percent
'lower the volume' ->
   mycroft.volume.decrease {'percent': 0.1}
   speak volume_set_percent
'maximum volume' ->
   mycroft.volume.set {'percent': 1.0}
   speak volume_max
'reset the volume' ->
   mycroft.volume.set {'percent': 0.7}
'mute' ->
   mycroft.volume.mute {}
'how loud is it' ->
   speak volume_current
```

`speak` shows the name of the dialog file. The text comes from `locale/<language>/<name>.dialog`.

## Messages that the skill sends

| Message | Data | When |
| :--- | :--- | :--- |
| `mycroft.volume.get` | none | before a relative change, and for "how loud is it" |
| `mycroft.volume.set` | `percent` | a number, a named level, maximum, reset |
| `mycroft.volume.increase` | `percent`, the step | louder |
| `mycroft.volume.decrease` | `percent`, the step | quieter |
| `mycroft.volume.mute` | none | mute |
| `mycroft.volume.unmute` | none | unmute |
| `mycroft.volume.mute.toggle` | none | toggle |

`percent` is a fraction: 0.75 is 75 %. The skill does not limit a number in the sentence, so "set the volume to 150" sends 1.5. A volume plugin must limit the value itself.

## Reply that the skill expects

The plugin answers `mycroft.volume.get` with `mycroft.volume.get.response` and the data `{"percent": <0.0 to 1.0>}`. When no reply arrives, the skill speaks `error_get_volume.dialog` and stops the command with a `TimeoutError`. OpenVoiceOS then also speaks its general skill error.

---
[← Voice commands](voice-commands.md) · [Home](index.md)
