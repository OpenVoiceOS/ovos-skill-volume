# Voice commands
<!-- agent-hint
covers: which commands the skill understands, what each one does, and examples by language
source: __init__.py:VolumeSkill, locale/
generated: no
verify: f=docs/voice-commands.md; diff <(grep -oP '^\| `\K\w+(?=\.intent`)' $f | sort) <(ls locale/en-US | grep -oP '\w+(?=\.intent)' | sort) && n=$(grep -cP '^\| [a-z]{2,3}(-[A-Z]{2})? \| "' $f) && test "$n" -gt 0 && ! grep -P '^\| [a-z]{2,3}(-[A-Z]{2})? \| "' $f | tr -d '"' | while IFS='|' read -r _ l a b c _; do for s in "$a" "$b" "$c"; do cat locale/$(xargs <<<"$l")/*.intent | grep -qxF "$(sed 's/^ *//;s/ *$//' <<<"$s")" || echo "$l $s"; done; done | grep .
see: bus-messages.md
-->

This page lists what you can say and what happens.

## Commands

| Intent | Example | Effect |
| :--- | :--- | :--- |
| `change_volume.intent` | "set the volume to 75 percent" | Sets the volume to the number, 0 to 100. With no number, the skill asks "To what volume?". An answer with no number gets "I could not query the current volume". |
| `increase_volume.intent` | "turn up the volume" | Adds 10 points, or the number in the sentence. |
| `less_volume.intent` | "lower the volume" | Removes 10 points, or the number in the sentence. |
| `volume_level.intent` | "set the volume to low" | Sets a named level (see the next table). |
| `volume_max_boost.intent` | "volume all the way up" | Sets 100 %. |
| `volume_reset.intent` | "reset the volume" | Sets 70 %. |
| `volume_mute.intent` | "mute" | Turns the sound off. |
| `volume_unmute.intent` | "unmute" | Turns the sound on again. |
| `volume_mute_toggle.intent` | "toggle the sound" | Mutes, or unmutes when the sound is off. |
| `current_volume.intent` | "how loud is it" | Speaks the current volume. |

The sentences for each intent are in `locale/<language>/<intent>`.

## Named levels

| Level | English words | Volume |
| :--- | :--- | :--- |
| maximum | maximum, max, top, highest, full, loudest | 100 % |
| high | high, loud | 90 % |
| medium | medium, middle, normal, moderate | 70 % |
| default | default, preset, standard, regular | 70 % |
| low | low, quiet, minimum, lowest | 30 % |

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

Machine translation wrote many of the sentences, and some languages have no native review. A native speaker can help: [the validation guide](../test/end2end/NATIVE_VALIDATION.md) says what to check.

---
[Home](index.md) · [Bus messages →](bus-messages.md)
