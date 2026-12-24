# Volume Control
<!-- agent-hint
covers: what the volume skill does, how to install it, and what to say to it
source: __init__.py, locale/en-US/
generated: no
verify: python docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill controls the system volume by voice: louder, quieter, a set level, mute, and "how loud is it?".

## Install

The skill needs a second package, a volume plugin that changes the volume on your platform. Without one, "set the volume to 75 percent" still gets its normal answer but changes nothing (issue [#216](https://github.com/OpenVoiceOS/ovos-skill-volume/issues/216)), and "turn up the volume" gets an error.

| Platform | Volume plugin |
| :--- | :--- |
| Linux with ALSA | [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa) |
| Linux with PulseAudio | [ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio) |
| Android with Termux | [ovos-PHAL-plugin-termux](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-termux), which is not on PyPI: install it from its repository |

```bash
uv pip install ovos-skill-volume ovos-PHAL-plugin-alsa
```

Run it in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The stable release needs `ovos-workshop` below 8, and it understands fewer sentences and languages than these pages show. On a pre-release of OpenVoiceOS, add `--prerelease=allow`. Without it, the command replaces `ovos-workshop` with a version that is too old.

The ALSA plugin compiles `pyalsaaudio`, so the system needs a C compiler and the ALSA headers (`libasound2-dev` on Debian). The skill has no settings.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "set the volume to 75 percent" | volume at 75 % | "Volume set to 75 percent" |
| "turn up the volume" | 10 points louder | "Volume set to 60 percent" |
| "lower the volume" | 10 points quieter | "Volume set to 40 percent" |
| "maximum volume" | volume at 100 % | "Volume set to maximum level" |
| "reset the volume" | volume at 70 % | nothing |
| "mute" | sound off | nothing |
| "how loud is it" | no change | "The volume is at 50" |

The answers assume a volume of 50 % before each command. The skill has more than one wording for most answers and picks one at random.

Other languages work the same way: "aumenta o som" (pt-PT), "coupe le son" (fr-FR), "mach lauter" (de-DE). [Voice commands](docs/voice-commands.md) has examples for more languages.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | every intent, the named levels, and examples by language |
| [Bus messages](docs/bus-messages.md) | what the skill sends to a volume plugin, with a script that shows it |

The [technical manual](https://openvoiceos.github.io/beta-technical-manual/phal/) explains volume plugins and the rest of the hardware layer.

## Credits

Mycroft AI wrote the original skill.

## License

[Apache License 2.0](LICENSE)
