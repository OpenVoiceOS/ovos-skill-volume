"""The words of the sentence say whether a number is a target or a step.

"Turn the volume up to 70" sets 70 and "turn the volume up 10" adds 10,
whichever of the three volume intents the engine picks.
"""
from unittest.mock import MagicMock, Mock

import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

from ovos_skill_volume import VolumeSkill

SET, UP, DOWN = "mycroft.volume.set", "mycroft.volume.increase", "mycroft.volume.decrease"
HANDLERS = ("handle_change_volume_intent", "handle_increase_volume_intent",
            "handle_less_volume_intent")
SENTENCES = {
    "ca-ES": [("apuja el volum a uns 70", SET, 70), ("el volum no més alt que 40", None, 40),
              ("apuja el volum al 70", SET, 70), ("abaixa el volum a 30", SET, 30),
              ("apuja el volum fins al 70 per cent", SET, 70),
              ("apuja el volum un 10 per cent", UP, 10), ("abaixa el volum un deu per cent", DOWN, 10),
              ("posa el volum més o menys a 40", SET, 40)],
    "da-DK": [("skru op til omkring 70", SET, 70), ("lydstyrke ikke højere end 40", None, 40),
              ("skru lydstyrken op til 70", SET, 70), ("skru lydstyrken ned til 30", SET, 30),
              ("skru op på 40", SET, 40),
              ("skru lydstyrken op med 10", UP, 10), ("skru lydstyrken ned med 10", DOWN, 10)],
    "de-DE": [("dreh die Lautstärke auf etwa 70 hoch", SET, 70), ("Lautstärke nicht lauter als 40", None, 40),
              ("erhöhe die Lautstärke auf 70", SET, 70), ("reduziere die Lautstärke auf 30", SET, 30),
              ("dreh die Lautstärke auf 30 runter", SET, 30), ("erhöhe die Lautstärke bis zu 50", SET, 50),
              ("dreh die Lautstärke runter auf 30", SET, 30),
              ("erhöhe die Lautstärke um 10", UP, 10), ("dreh die Lautstärke um 10 runter", DOWN, 10),
              ("mach 10 lauter", UP, 10)],
    "en-US": [("turn the volume up to 70", SET, 70), ("turn the volume down to 30", SET, 30),
              ("raise volume to 50", SET, 50), ("reduce volume to 20", SET, 20),
              ("turn it up to forty", SET, 40), ("turn it up to a hundred", SET, 100),
              ("turn it up to 11", SET, 11), ("turn the volume down to 0", SET, 0),
              ("change the volume from 20 to 40", SET, 40), ("lower the volume from 40 to 20", SET, 20),
              ("don't turn it up, set it to 20", SET, 20), ("i want to turn the volume up by 10", UP, 10),
              ("don't turn it up, turn it down by 10", DOWN, 10),
              ("set the volume to no more than 40", None, 40), ("volume no higher than 40", None, 40),
              ("turn it up to about 40", SET, 40), ("turn it down to around thirty", SET, 30),
              ("turn it up by about 10", UP, 10),
              ("turn the volume up by 10", UP, 10), ("turn the volume down by 10", DOWN, 10),
              ("turn the volume up 10", UP, 10), ("turn up the volume 10", UP, 10),
              ("increase volume 20", UP, 20), ("turn the volume down 10", DOWN, 10),
              ("make it 10 percent louder", UP, 10)],
    "es-CO": [("sube el volumen a unos 70", SET, 70), ("volumen no más alto que 40", None, 40),
              ("sube el volumen al 70", SET, 70), ("bájale el volumen a 30", SET, 30),
              ("baja el volumen hasta 30", SET, 30), ("pon el volumen más o menos al 40", SET, 40),
              ("súbele al volumen un 10 por ciento", None, 10),
              ("sube el volumen un diez por ciento", UP, 10)],
    "es-ES": [("sube el volumen a un 70 por ciento", SET, 70),
              ("sube el volumen hasta un 70 por ciento", SET, 70),
              ("sube el volumen a cerca de 70", SET, 70), ("volumen no más alto que 40", None, 40),
              ("sube el volumen al 70", SET, 70), ("baja el volumen al 30", SET, 30),
              ("sube el volumen hasta el 70", SET, 70),
              ("sube el volumen un 10 por ciento", UP, 10),
              ("sube el volumen un diez por ciento", UP, 10),
              ("baja el volumen un diez por ciento", DOWN, 10)],
    "fr-FR": [("monte le volume à environ 70", SET, 70), ("volume pas plus fort que 40", None, 40),
              ("monte le volume à 70", SET, 70), ("baisse le volume à 30", SET, 30),
              ("monte le volume jusqu'à soixante-dix pour cent", SET, 70),
              ("mets le volume plus ou moins à 40", SET, 40),
              ("monte le volume de 10", UP, 10), ("baisse le volume de 10", DOWN, 10)],
    "gl-ES": [("sobe o volume a uns 70", SET, 70), ("volume non máis alto que 40", None, 40),
              ("sobe o volume ao 70", SET, 70), ("baixa o volume ata 30", SET, 30),
              ("sobe o volume un 10 por cento", UP, 10), ("baixa o volume un dez por cento", DOWN, 10)],
    "it-IT": [("alza il volume a circa 70", SET, 70), ("volume non più alto di 40", None, 40),
              ("alza il volume al 70", SET, 70), ("abbassa il volume a 30", SET, 30),
              ("alza il volume all'80 per cento", SET, 80), ("alza il volume fino a 70", SET, 70),
              ("alza il volume di 10", UP, 10), ("abbassa il volume di 10", DOWN, 10)],
    "nb-NO": [("skru opp til omtrent 70", SET, 70), ("volum ikke høyere enn 40", None, 40),
              ("skru volumet opp til 70", SET, 70), ("skru volumet ned til 30", SET, 30),
              ("skru volumet opp med 10", UP, 10), ("skru volumet ned med 10", DOWN, 10)],
    "nl-NL": [("verhoog het volume naar ongeveer 70", SET, 70), ("volume niet hoger dan 40", None, 40),
              ("verhoog het volume naar 70", SET, 70), ("verlaag het volume tot 30", SET, 30),
              ("draai het geluid omlaag naar 30", SET, 30), ("zet het volume hoger op 40", SET, 40),
              ("verhoog het volume met 10", UP, 10), ("verlaag het volume met 10", DOWN, 10)],
    "pl-PL": [("zwiększ głośność do około 70", SET, 70), ("głośność nie wyżej niż 40", None, 40),
              ("zwiększ głośność do 70", SET, 70), ("zmniejsz głośność do 30", SET, 30),
              ("zwiększ głośność do siedemdziesięciu procent", SET, 70),
              ("zwiększ głośność o 10", UP, 10), ("zmniejsz głośność o 10", DOWN, 10)],
    "pt-BR": [("aumenta o volume para uns 70", SET, 70), ("volume não mais alto que 40", None, 40),
              ("aumenta o volume para 70", SET, 70), ("abaixa o volume até 30", SET, 30),
              ("coloca o volume mais ou menos em 40", None, 40),
              ("aumenta o volume em 10", UP, 10), ("abaixa o volume em 10", DOWN, 10)],
    "pt-PT": [("sobe o volume para cerca de 70", SET, 70), ("volume não mais alto do que 40", None, 40),
              ("sobe o volume para 70", SET, 70), ("baixa o volume para os 30 por cento", SET, 30),
              ("sobe o volume até aos 70", SET, 70), ("mete o volume no 40", SET, 40),
              ("alterar o volume no 40", SET, 40), ("sobe o volume a setenta por cento", SET, 70),
              ("sobe o volume em 10", UP, 10), ("baixa o volume 10 por cento", DOWN, 10)],
    "ru-RU": [("увеличь громкость до примерно 70", SET, 70), ("громкость не выше 40", None, 40),
              ("увеличь громкость до 70", SET, 70), ("уменьши громкость до 30", SET, 30),
              ("увеличь громкость до семидесяти", SET, 70),
              ("увеличь громкость на 10", UP, 10), ("уменьши громкость на 10", DOWN, 10)],
    "sv-SE": [("höj volymen till ungefär 70", SET, 70), ("volym inte högre än 40", None, 40),
              ("höj volymen till 70", SET, 70), ("minska volymen till 30", SET, 30),
              ("sänk volymen med 10", DOWN, 10), ("höj volymen med 10", UP, 10)],
}
# None: the intent decides, because no word names a direction, or because a
# target word stands near the number but not next to it
BY_INTENT = dict(zip(HANDLERS, (SET, UP, DOWN)))
A_WORD_BEFORE_THE_NUMBER = {
    "ca-ES": ["apuja el volum al nivell 5", "baixa el volum al nivell 3"],
    "da-DK": ["skru lydstyrken op til niveau 5", "skru lydstyrken ned til niveau 3"],
    "de-DE": ["dreh die Lautstärke hoch auf Stufe 5", "reduziere die Lautstärke auf genau 30",
              "dreh die Lautstärke auf Stufe 3 runter"],
    "en-US": ["set the volume up to level 40", "turn the volume up to exactly 50",
              "lower the volume to only 20", "reduce the volume to just 20",
              "volume no higher than level 40"],
    "es-CO": ["sube el volumen al nivel 5", "bájale el volumen al nivel 3"],
    "es-ES": ["sube el volumen al nivel 5", "baja el volumen a nivel 3"],
    "fr-FR": ["monte le volume au niveau 5", "baisse le volume au niveau 3"],
    "gl-ES": ["sobe o volume ao nivel 5", "baixa o volume ao nivel 3"],
    "it-IT": ["alza il volume al livello 5", "abbassa il volume al livello 3"],
    "nb-NO": ["skru volumet opp til nivå 5", "skru volumet ned til nivå 3"],
    "nl-NL": ["verhoog het volume naar niveau 5", "zet het volume lager op stand 3"],
    "pl-PL": ["zwiększ głośność do poziomu 5", "zmniejsz głośność do poziomu 3"],
    "pt-BR": ["aumenta o volume para o nível 5", "abaixa o volume para o nível 3"],
    "pt-PT": ["sobe o volume para o nível 5", "sobe o volume até ao nível 5"],
    "ru-RU": ["увеличь громкость до уровня 5", "уменьши громкость до уровня 3"],
    "sv-SE": ["höj volymen till nivå 5", "sänk volymen till nivå 3"],
}


@pytest.fixture(scope="module")
def skill():
    skill = VolumeSkill()
    skill._startup(FakeBus(), "ovos-skill-volume.openvoiceos")
    skill._query_volume = Mock(return_value=50)
    skill.speak_dialog = MagicMock()
    skill.get_response = MagicMock(return_value=None)
    yield skill
    skill.default_shutdown()


def _changes(skill, handler, utterance, lang):
    """The volume messages of one run of the handler: (type, percent)."""
    sent = []
    skill.bus.emit = lambda message: sent.append((message.msg_type, message.data.get("percent")))
    getattr(skill, handler)(Message("volume.intent", {"utterance": utterance}, {"lang": lang}))
    return [change for change in sent if change[0] in (SET, UP, DOWN)]


@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("lang, utterance, change, number", [
    (lang, *row) for lang, rows in SENTENCES.items() for row in rows])
def test_the_words_decide_and_not_the_intent(skill, handler, lang, utterance, change, number):
    assert _changes(skill, handler, utterance, lang) == [
        (change or BY_INTENT[handler], number / 100)]


@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("lang, utterance", [
    (lang, utterance) for lang, rows in A_WORD_BEFORE_THE_NUMBER.items() for utterance in rows])
def test_a_word_between_target_and_number_leaves_it_to_the_intent(skill, handler, lang, utterance):
    number = int("".join(char for char in utterance if char.isdigit()))
    assert _changes(skill, handler, utterance, lang) == [(BY_INTENT[handler], number / 100)]


@pytest.mark.parametrize("lang, utterance, number", [
    ("en-US", "volume 40", 40),
    # these locales have no target words
    ("eu-ES", "igo bolumena 40ra", 40),
    ("fa-IR", "صدا 40 درصد", 40),
    ("kab", "ali taɣect ɣer 40", 40),
    ("oc-FR", "aumenta lo volum a 40", 40),
])
@pytest.mark.parametrize("handler", HANDLERS)
def test_a_sentence_without_such_a_word_follows_its_intent(skill, handler, lang, utterance, number):
    assert _changes(skill, handler, utterance, lang) == [(BY_INTENT[handler], number / 100)]


@pytest.mark.parametrize("handler, change", [
    ("handle_change_volume_intent", []),
    ("handle_increase_volume_intent", [(UP, 0.1)]),
    ("handle_less_volume_intent", [(DOWN, 0.1)]),
])
@pytest.mark.parametrize("utterance", ["turn it up", "turn it down", "change the volume"])
def test_without_a_number_the_intent_decides(skill, handler, change, utterance):
    assert _changes(skill, handler, utterance, "en-US") == change


def test_a_target_at_full_volume_lowers_it(skill):
    skill._query_volume.return_value = 100
    try:
        assert _changes(skill, "handle_increase_volume_intent",
                        "turn the volume up to 70", "en-US") == [(SET, 0.7)]
    finally:
        skill._query_volume.return_value = 50
