# ovos-skill-volume

OpenVoiceOS skill that controls the system volume by voice. It turns a sentence into a `mycroft.volume.*` bus message, and a PHAL plugin (`ovos-PHAL-plugin-alsa`, `ovos-PHAL-plugin-termux`) changes the volume.

## Map

| Path | Content |
| :--- | :--- |
| `__init__.py` | the whole skill: `VolumeSkill`, one handler for each intent |
| `locale/<lang>/` | `.intent`, `.voc`, `.dialog`, `.entity` and `.blacklist` files, and `skill.json` |
| `test/unittests/` | unit tests, no intent engine |
| `test/end2end/` | routing tests on ovoscope, with golden sentences for each language and negative sentences for most |
| `docs/` | user and plugin-author pages, index in `docs/index.md` |

The repository root is the package `ovos_skill_volume` (`package-dir` in `pyproject.toml`). The entry point is `ovos-skill-volume.openvoiceos` in the group `ovos.plugin.skill`.

## Setup and test

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test/unittests
.venv/bin/python -m pytest test/end2end
```

## Rules

- Open pull requests against `dev`. Never edit `version.py`: the release workflow writes it.
- Every locale has the same `.intent` files (`test/unittests/test_locale_intent_parity.py`).
- A golden sentence is never a line of an `.intent` file. `test/end2end/NATIVE_VALIDATION.md` gives the rules for golden and negative rows.
- The volume is a fraction on the bus (0.75) and a percentage in speech (75).
- A page in `docs/` has an `agent-hint` comment with a `verify` command. Run it from the repository root, in a venv that has the skill.
