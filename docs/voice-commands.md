# Voice commands
<!-- agent-hint
covers: which commands the skill understands, what each one does, and examples by language
source: __init__.py:VolumeSkill, locale/
generated: no
verify: python docs/check_examples.py
see: bus-messages.md
-->

This page lists what you can say and what happens.

## Commands

| Intent | You say | Result | It answers |
| :--- | :--- | :--- | :--- |
| `change_volume.intent` | "set the volume to 75 percent" | volume at 75 % | "Volume set to 75 percent" |
| `increase_volume.intent` | "turn up the volume" | 10 points louder | "Volume set to 60 percent" |
| `less_volume.intent` | "lower the volume" | 10 points quieter | "Volume set to 40 percent" |
| `volume_level.intent` | "maximum volume" | volume at 100 % | "Volume set to maximum level" |
| `volume_max_boost.intent` | "volume all the way up" | volume at 100 % | "Volume set to maximum level" |
| `volume_reset.intent` | "reset the volume" | volume at 70 % | nothing |
| `volume_mute.intent` | "mute" | sound off | nothing |
| `volume_unmute.intent` | "unmute" | sound on | nothing |
| `volume_mute_toggle.intent` | "toggle the sound" | sound off, or on when it is off | nothing |
| `current_volume.intent` | "how loud is it" | no change | "The volume is at 50" |

The answers assume a volume of 50 % before each command.

- **A number for louder and quieter.** A number in the sentence replaces the step of 10 points.
- **No number, as in "volume change".** The skill asks "To what volume?", and asks again when the answer has no number. After silence or "cancel" it says "I could not query the current volume", which is the wrong message (issue [#215](https://github.com/OpenVoiceOS/ovos-skill-volume/issues/215)).
- **A number above 100.** The skill sends it as it is, and the volume plugins of the README stop at 100 % (issue [#214](https://github.com/OpenVoiceOS/ovos-skill-volume/issues/214)).

The sentences for each intent are in `locale/<language>/<intent>`.

## Named levels

| Level | English words | Volume |
| :--- | :--- | :--- |
| max | maximum, max, top, highest, full, loudest | 100 % |
| high | high, loud | 90 % |
| medium | medium, middle, normal, moderate | 70 % |
| low | low, quiet, minimum, lowest | 30 % |
| default | default, preset, standard, regular | 70 % |

Each language has its own words, in `locale/<language>/level_*.voc`.

## Languages

| Language | Louder | Mute | Ask |
| :--- | :--- | :--- | :--- |
| pt-PT | "aumenta o som" | "desliga o som" | "diz-me o volume" |
| pt-BR | "aumenta o som" | "desliga o som" | "me diz o volume" |
| es-CO | "sube el sonido" | "apaga el sonido" | "dime el volumen" |
| fr-FR | "monte le son" | "coupe le son" | "dis-moi le volume" |
| it-IT | "aumenta il volume" | "spegni l'audio" | "dimmi il volume" |
| de-DE | "mach lauter" | "mach den Ton aus" | "sag mir die Lautstärke" |
| nl-NL | "harder graag" | "zet het geluid uit" | "vertel me het volume" |
| da-DK | "skru op for lyden" | "slå lyden fra" | "sig mig lydstyrken" |
| kab | "ali imesli" | "sens imesli" | "ini-yi taɣect" |
| hi-IN | not supported | | |
| bn-IN | not supported | | |
| mwr | not supported | | |

This command prints every supported language:

```bash
ls locale
```

Machine translation wrote many of the sentences, and some languages have no native review. A native speaker can correct the files in `locale/<language>/`. The test sentences also need a check: [the validation guide](../test/end2end/NATIVE_VALIDATION.md) explains how.

---
[Home](index.md) · [Bus messages →](bus-messages.md)
