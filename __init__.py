import re
from collections.abc import Iterable
from fractions import Fraction
from itertools import zip_longest

from numtag import NumberMention, Reason, tag_numbers
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

MIN_VOLUME = 0
MAX_VOLUME = 100
DEFAULT_STEP = 10


def _value(mention: NumberMention) -> float:
    return float(Fraction(mention.value))


def _any_of(words: Iterable[str]) -> str:
    """A regular expression for one of the words, the longest first."""
    return "|".join(re.escape(word) for word in sorted(words, key=len, reverse=True))


def _ends_with(text: str, words: list[str]) -> bool:
    return bool(words) and bool(
        re.search(rf"(?<!\w)(?:{_any_of(words)})\s*$", text, re.IGNORECASE))


class VolumeSkill(OVOSSkill):
    @classproperty
    def runtime_requirements(self):
        return RuntimeRequirements(internet_before_load=False,
                                   network_before_load=False,
                                   gui_before_load=False,
                                   requires_internet=False,
                                   requires_network=False,
                                   requires_gui=False,
                                   no_internet_fallback=True,
                                   no_network_fallback=True,
                                   no_gui_fallback=True)

    def _query_volume(self, message):
        response = self.bus.wait_for_response(message.forward("mycroft.volume.get"))
        if response:
            return int(response.data["percent"] * 100)
        else:
            self.speak_dialog("error_get_volume")
            raise TimeoutError("Failed to get volume")

    def _amounts(self, utterance: str) -> list[NumberMention]:
        """The numbers of the utterance. A lone article ("um pouco") is no
        amount, and neither is the article of the number after it ("un diez
        por ciento")."""
        mentions = [mention for mention in tag_numbers(utterance, self.lang)
                    if Reason.ARTICLE not in mention.reasons]
        return [mention for mention, after in zip_longest(mentions, mentions[1:])
                if not (after and mention.value == "1"
                        and utterance[mention.char_span[1]:after.char_span[0]].isspace())]

    def _read_change(self, utterance: str, direction: int) -> tuple[float | None, int]:
        """The amount that the utterance names, and what to do with it: add it
        (1), subtract it (-1) or set it (0).

        A number after a target word ("to 40") is set. Another number follows
        the direction that the words name ("down 10"), else ``direction``, the
        one of the matched intent. A locale without ``to.voc`` always follows
        the intent, and so does a limit ("no higher than 40"). The first number
        counts: in "cinquante pour cent" numtag also reads "cent" as 100.
        """
        amounts = self._amounts(utterance)
        if not amounts:
            return None, direction
        target_words = self.voc_list("to")
        if not target_words:
            return _value(amounts[0]), direction
        for amount in amounts:
            if _ends_with(utterance[:amount.char_span[0]], target_words):
                return _value(amount), 0
        before_number = utterance[:amounts[0].char_span[0]]
        if _ends_with(before_number, self.voc_list("than")):
            return _value(amounts[0]), direction

        signs = {word: 1 for word in self.voc_list("louder")}
        signs.update({word: -1 for word in self.voc_list("quieter")})
        named = [(match.start(), signs[match[0].lower()]) for match in
                 re.finditer(rf"(?<!\w)(?:{_any_of(signs)})(?!\w)", utterance, re.IGNORECASE)]
        # "don't turn it up, turn it down by 10": the last one before the number
        before = [sign for start, sign in named if start < len(before_number)]
        if before:
            direction = before[-1]
        elif named:
            direction = named[0][1]
        return _value(amounts[0]), direction

    def _change_volume(self, message, amount: float, direction: int):
        """Set the volume to the amount (0), or add (1) or subtract (-1) it."""
        if direction == 0:
            if amount >= 100:
                self.speak_dialog("volume_max")
            else:
                self.speak_dialog("volume_set_percent", data={"level": int(amount)})
            self.bus.emit(message.forward("mycroft.volume.set", {"percent": amount / 100}))
            return
        volume = self._query_volume(message)
        if direction > 0 and volume == MAX_VOLUME:
            self.speak_dialog("volume_max_already")
            return
        self.bus.emit(message.forward(
            "mycroft.volume.increase" if direction > 0 else "mycroft.volume.decrease",
            {"percent": amount / 100}))
        level = min(MAX_VOLUME, max(MIN_VOLUME, int(volume + direction * amount)))
        self.speak_dialog("volume_set_percent", data={"level": level})

    # intents
    @intent_handler("change_volume.intent")
    def handle_change_volume_intent(self, message):
        amount, direction = self._read_change(message.data["utterance"], 0)
        if amount is None:

            def amount_validator(response):
                amounts = self._amounts(response)
                if amounts:
                    return MIN_VOLUME <= _value(amounts[0]) <= MAX_VOLUME
                return None

            response = self.get_response(
                "volume_change_amount", validator=amount_validator
            )
            amounts = self._amounts(response) if response is not None else []
            if not amounts:
                self.speak_dialog("error_get_volume")
                return
            amount = _value(amounts[0])
        self._change_volume(message, amount, direction)

    @intent_handler("less_volume.intent")
    def handle_less_volume_intent(self, message):
        self._step_volume(message, -1)

    @intent_handler("increase_volume.intent")
    def handle_increase_volume_intent(self, message):
        self._step_volume(message, 1)

    def _step_volume(self, message, direction: int):
        amount, direction = self._read_change(message.data["utterance"], direction)
        if direction != 0:
            amount = amount or DEFAULT_STEP
        self._change_volume(message, amount, direction)

    # level word -> (voc filename, volume percent), most specific first
    _LEVEL_VOCS = (
        ("level_max", 1.0),
        ("level_high", 0.9),
        ("level_medium", 0.7),
        ("level_low", 0.3),
        ("level_default", 0.7),
    )

    def _set_volume_level(self, message, percent):
        self.bus.emit(message.forward("mycroft.volume.set", {"percent": percent}))
        if percent == 1.0:
            self.speak_dialog("volume_max")

    @intent_handler("volume_level.intent")
    def handle_set_volume_level(self, message):
        # volume_level.intent carries no slot: the level word is inlined
        # into the template from level.voc, so a bare digit can never match
        # this intent in the first place. Which level it is gets resolved
        # here by matching the whole utterance against each level voc.
        utterance = message.data.get("utterance", "")
        for voc_filename, percent in self._LEVEL_VOCS:
            if self.voc_match(utterance, voc_filename, exact=False):
                self._set_volume_level(message, percent)
                return
        self.speak_dialog("volume_level_unknown", data={"level": utterance})

    @intent_handler("volume_max_boost.intent")
    def handle_max_volume_boost_intent(self, message):
        self._set_volume_level(message, 1.0)

    @intent_handler("volume_reset.intent")
    def handle_reset_volume_intent(self, message):
        self._set_volume_level(message, 0.7)

    @intent_handler("volume_mute.intent")
    def handle_mute_intent(self, message):
        self.bus.emit(message.forward("mycroft.volume.mute"))

    @intent_handler("volume_unmute.intent")
    def handle_unmute_intent(self, message):
        self.bus.emit(message.forward("mycroft.volume.unmute"))

    @intent_handler("volume_mute_toggle.intent")
    def handle_toggle_unmute_intent(self, message):
        self.bus.emit(message.forward("mycroft.volume.mute.toggle"))

    @intent_handler("current_volume.intent")
    def handle_query_volume(self, message):
        volume = self._query_volume(message)
        self.speak_dialog("volume_current", data={"volume": volume})
