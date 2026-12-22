# Volume Control documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

Change the volume of an OpenVoiceOS device with your voice.

One sentence sets any level from 0 to 100: "set the volume to 75 percent".

## Quickstart

```bash
uv pip install --prerelease=allow ovos-skill-volume ovos-PHAL-plugin-alsa
```

Restart OpenVoiceOS, then say "how loud is it". The answer is the volume, for example "The volume is at 50".

If the answer is "I could not query the current volume", usually no volume plugin replied. The [README](../README.md#install) lists the plugin for each platform.

## Pages

| Page | What you get there |
| :--- | :--- |
| [Voice commands](voice-commands.md) | every intent, the named levels, and examples by language |
| [Bus messages](bus-messages.md) | what the skill sends to a volume plugin, with a script that shows it |
