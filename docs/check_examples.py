"""Run the examples on the pages and compare them with the text. Exit 1 on a difference.

    python docs/check_examples.py

Run it in a venv that has the skill. It needs no sound hardware.
"""
import re
import subprocess
import sys
from pathlib import Path

from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus
from ovos_utils.log import LOG

from ovos_skill_volume import VolumeSkill

ROOT = Path(__file__).resolve().parents[1]
LOCALE = ROOT / "locale"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
SKILL_ID = "ovos-skill-volume.openvoiceos"

# Commands that this script does not run, with the reason.
NOT_RUN = {
    "uv pip install ovos-skill-volume ovos-PHAL-plugin-alsa": "installs packages",
    "ls locale": "its output is not on the page",
}
RESULTS = {
    "mycroft.volume.set": "volume at {} %",
    "mycroft.volume.increase": "{} points louder",
    "mycroft.volume.decrease": "{} points quieter",
    "mycroft.volume.mute": "sound off",
    "mycroft.volume.unmute": "sound on",
    "mycroft.volume.mute.toggle": "sound off, or on when it is off",
}
errors = []


def check(where, expected, found):
    if expected != found:
        errors.append(f"{where}\n  expected: {expected}\n  on page:  {found}")


def table(page, header):
    """The cells of each row of the table that starts with this header."""
    body = page.read_text().split(f"\n{header}\n")[1].split("\n\n")[0]
    return [[cell.strip(' `"') for cell in row.strip("|").split("|")] for row in body.splitlines()[1:]]


def words(lang, voc):
    return re.findall(r"[^(|)\n]+", (LOCALE / lang / f"{voc}.voc").read_text())


def matches(sentence, intent):
    """True when a template of the en-US intent file gives this sentence."""
    for line in (LOCALE / "en-US" / intent).read_text().splitlines():
        line = line.replace("<level>", f"({'|'.join(words('en-US', 'level'))})").replace(" ", " *")
        line = re.sub(r"\{\w+\}", ".+", line).replace("(", "(?:").replace("[", "(?:").replace("]", ")?")
        if re.fullmatch(line, sentence):
            return True
    return False


LOG.set_level("ERROR")
bus = FakeBus()
sent = []
bus.on("mycroft.volume.get", lambda m: bus.emit(m.response({"percent": 0.5})))
for topic in [*RESULTS, "speak"]:
    bus.on(topic, sent.append)
skill = VolumeSkill(bus=bus, skill_id=SKILL_ID)

commands = ROOT / "docs/voice-commands.md"
rows = table(commands, "| Intent | You say | Result | It answers |")
check("voice-commands.md: intents", sorted(p.name for p in (LOCALE / "en-US").glob("*.intent")), sorted(r[0] for r in rows))
for intent, sentence, result, answer in rows:
    check(f"{sentence!r} is in {intent}", True, matches(sentence, intent))
    sent.clear()
    bus.emit(Message(f"{SKILL_ID}:{intent}", {"utterance": sentence}))
    ran, answers = "no change", ["nothing"]
    for message in sent:
        if message.msg_type == "speak":
            meta = message.data["meta"]
            lines = (LOCALE / "en-US" / f"{meta['dialog']}.dialog").read_text().splitlines()
            answers = [line.format(**meta["data"]) for line in lines]
        else:
            ran = RESULTS[message.msg_type].format(round(message.data.get("percent", 0) * 100))
    check(f"result of {sentence!r}", ran, result)
    check(f"answer to {sentence!r} is one of {answers}", True, answer in answers)
for row in table(ROOT / "README.md", "| You say | Result | It answers |"):
    check(f"README.md: {row} is a row of voice-commands.md", True, row in [r[1:] for r in rows])

check("voice-commands.md: levels",
      [[voc.removeprefix("level_"), ", ".join(words("en-US", voc)), f"{round(level * 100)} %"]
       for voc, level in VolumeSkill._LEVEL_VOCS],
      table(commands, "| Level | English words | Volume |"))
for lang, *sentences in table(commands, "| Language | Louder | Mute | Ask |"):
    if sentences[0] == "not supported":
        check(f"{lang} has a locale", False, (LOCALE / lang).exists())
        continue
    for intent, sentence in zip(("increase_volume", "volume_mute", "current_volume"), sentences):
        lines = (LOCALE / lang / f"{intent}.intent").read_text().splitlines()
        check(f"{lang}: {sentence!r} is in {intent}.intent", True, sentence in lines)
for sentence, lang in re.findall(r'"([^"]+)" \((\w+-\w+)\)', (ROOT / "README.md").read_text()):
    lines = "\n".join(p.read_text() for p in (LOCALE / lang).glob("*.intent")).splitlines()
    check(f"README.md: {sentence!r} is in {lang}", True, sentence in lines)

check("bus-messages.md: messages", sorted(set(re.findall(r'"(mycroft\.volume\.[a-z.]+)"', (ROOT / "__init__.py").read_text()))),
      sorted(r[0] for r in table(ROOT / "docs/bus-messages.md", "| Message | Data | When |")))
check("index.md: page list", sorted(p.name for p in PAGES[1:] if p.name != "index.md"),
      sorted(re.findall(r"^\| \[[^]]+\]\((\S+\.md)\)", (ROOT / "docs/index.md").read_text(), re.M)))

for page in PAGES:
    blocks = re.findall(r"^```(\w+)\n(.*?)\n```$", page.read_text(), re.S | re.M)
    for i, (kind, text) in enumerate(blocks):
        if kind == "python":
            run = subprocess.run([sys.executable, "-c", text], cwd=ROOT, capture_output=True, text=True)
            check(f"{page.name}: output of the example {run.stderr[-500:] if run.returncode else ''}",
                  run.stdout.splitlines(), blocks[i + 1][1].splitlines())
        elif kind == "bash":
            print(f"NOT RUN ({NOT_RUN.get(text, 'unknown')}): {text}")
            check(f"{page.name}: command is in NOT_RUN", True, text in NOT_RUN)

print("\n".join(errors) or "OK")
sys.exit(bool(errors))
