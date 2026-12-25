from fractions import Fraction

from numtag import Reason, UnsupportedLanguageError, tag_numbers
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

MIN_VOLUME = 0
MAX_VOLUME = 100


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

    def _extract_amount(self, utterance: str) -> float | None:
        """The first number of the utterance. The number that names the
        amount comes before the percent word, and in "cinquante pour cent"
        numtag also reads "cent" as 100. A lone article ("um pouco") is no
        amount. Raises UnsupportedLanguageError when numtag does not read the
        language: a Luxembourgish utterance matches the German intents."""
        for mention in tag_numbers(utterance, self.lang):
            if Reason.ARTICLE not in mention.reasons:
                return float(Fraction(mention.value))
        return None

    def _extract_step(self, utterance: str) -> float:
        """The amount of a relative change, 10 when the user names none."""
        try:
            return self._extract_amount(utterance) or 10
        except UnsupportedLanguageError:
            return 10

    # intents
    @intent_handler("change_volume.intent")
    def handle_change_volume_intent(self, message):
        try:
            volume_change = self._extract_amount(message.data["utterance"])
        except UnsupportedLanguageError:
            # no reply has an amount either, so do not ask
            self.speak_dialog("error_get_volume")
            return
        if volume_change is None:

            def amount_validator(response):
                amount = self._extract_amount(response)
                if amount is not None:
                    return MIN_VOLUME <= amount <= MAX_VOLUME
                return None

            response = self.get_response(
                "volume_change_amount", validator=amount_validator
            )
            if response is not None:
                volume_change = self._extract_amount(response)
            if volume_change is None:
                self.speak_dialog("error_get_volume")
                return
        if volume_change >= 100:
            self.speak_dialog("volume_max")
        else:
            self.speak_dialog("volume_set_percent", data={"level": int(volume_change)})
        self.bus.emit(
            message.forward("mycroft.volume.set", {"percent": volume_change / 100})
        )

    @intent_handler("less_volume.intent")
    def handle_less_volume_intent(self, message):
        volume = self._query_volume(message)
        volume_change = self._extract_step(message.data["utterance"])
        self.bus.emit(
            message.forward("mycroft.volume.decrease", {"percent": volume_change / 100})
        )
        self.speak_dialog(
            "volume_set_percent",
            data={"level": max(MIN_VOLUME, int(volume - volume_change))},
        )

    @intent_handler("increase_volume.intent")
    def handle_increase_volume_intent(self, message):
        volume = self._query_volume(message)
        if not (volume == MAX_VOLUME):
            volume_change = self._extract_step(message.data["utterance"])
            self.bus.emit(
                message.forward(
                    "mycroft.volume.increase", {"percent": volume_change / 100}
                )
            )
            self.speak_dialog(
                "volume_set_percent",
                data={"level": min(MAX_VOLUME, int(volume + volume_change))},
            )
        else:
            self.speak_dialog("volume_max_already")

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
