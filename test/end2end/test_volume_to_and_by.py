"""A sentence with a number reaches one of the three volume intents.

Which of the three it is does not matter: the handlers read the words
(``test/unittests/test_volume_to_and_by.py``).
"""
from random import Random

import pytest
from ovos_bus_client.message import Message
from ovos_utils.skills import get_non_properties
from ovoscope.routing import get_prototype_minicroft

SKILL_ID = "ovos-skill-volume.openvoiceos"
M2V = "ovos-m2v-prototype-pipeline"
PADATIOUS = "ovos-padatious-pipeline-plugin"
INTENTS = ("change_volume", "increase_volume", "less_volume")
# The model of padatious depends on the order in which the skill registers its
# intents, and ovos-workshop takes that order from a set, so each start differs.
ORDERS = 5
ISSUE = "OpenVoiceOS/ovos-skill-volume#TBD"
SENTENCES = {
    "ca-ES": ("apuja el volum al 70", "abaixa el volum al 30",
              "apuja el volum un 10 per cent", "abaixa el volum un 10 per cent",
              "apuja el volum un deu per cent"),
    "da-DK": ("skru lydstyrken op til 70", "skru lydstyrken ned til 30",
              "skru lydstyrken op med 10", "skru lydstyrken ned med 10"),
    "de-DE": ("erhöhe die Lautstärke auf 70", "reduziere die Lautstärke auf 30",
              "erhöhe die Lautstärke um 10", "reduziere die Lautstärke um 10",
              "dreh die Lautstärke auf 30 runter",
              "dreh die Lautstärke runter auf 30",
              "dreh die Lautstärke um 10 runter"),
    "en-US": ("turn the volume up to 70", "turn the volume down to 30",
              "turn the volume up by 10", "turn the volume down by 10",
              "turn the volume up 10",
              "turn up the volume 10",
              "increase volume 20",
              "turn the volume down 10",
              "raise volume to 50",
              "reduce volume to 20",
              "change the volume from 20 to 40"),
    "es-CO": ("sube el volumen al 70", "baja el volumen al 30",
              "sube el volumen un 10 por ciento", "baja el volumen un 10 por ciento",
              "sube el volumen un diez por ciento",
              "baja el volumen hasta 30"),
    "es-ES": ("sube el volumen al 70", "baja el volumen al 30",
              "sube el volumen un 10 por ciento", "baja el volumen un 10 por ciento",
              "sube el volumen un diez por ciento"),
    "fr-FR": ("monte le volume à 70", "baisse le volume à 30",
              "monte le volume de 10", "baisse le volume de 10"),
    "gl-ES": ("sobe o volume ao 70", "baixa o volume ao 30",
              "sobe o volume un 10 por cento", "baixa o volume un 10 por cento",
              "sobe o volume un dez por cento"),
    "it-IT": ("alza il volume al 70", "abbassa il volume al 30",
              "alza il volume di 10", "abbassa il volume di 10"),
    "nb-NO": ("skru volumet opp til 70", "skru volumet ned til 30",
              "skru volumet opp med 10", "skru volumet ned med 10"),
    "nl-NL": ("verhoog het volume naar 70", "verlaag het volume naar 30",
              "verhoog het volume met 10", "verlaag het volume met 10"),
    "pl-PL": ("zwiększ głośność do 70", "zmniejsz głośność do 30",
              "zwiększ głośność o 10", "zmniejsz głośność o 10"),
    "pt-BR": ("aumenta o volume para 70", "abaixa o volume para 30",
              "aumenta o volume em 10", "abaixa o volume em 10"),
    "pt-PT": ("sobe o volume para 70", "baixa o volume para 30",
              "sobe o volume em 10", "baixa o volume em 10",
              "altera o volume em 40",
              "altera o volume no 40",
              "podes alterar o volume em 40",
              "alterar o volume no 40",
              "mete o volume no 40",
              "volume nos 40 por cento"),
    "ru-RU": ("увеличь громкость до 70", "уменьши громкость до 30",
              "увеличь громкость на 10", "уменьши громкость на 10"),
    "sv-SE": ("höj volymen till 70", "sänk volymen till 30",
              "höj volymen med 10", "sänk volymen med 10",
              "minska volymen till 30",
              "ändra ljudet på volymen till 50",
              "ställ in ljudet på volymen till 50",
              "gör ljudet på volymen till 50",
              "ändra ljudet på volymen 50"),
}


# A sentence that misses all three intents, and where it goes, for some orders at least
KNOWN_GAPS = {}


@pytest.fixture(scope="module", params=range(ORDERS))
def order(request, tmp_path_factory):
    """Another registration order, and an empty model cache so that padatious trains again."""
    def shuffled(skill):
        names = sorted(get_non_properties(skill))
        Random(request.param).shuffle(names)
        return names

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("XDG_DATA_HOME", str(tmp_path_factory.mktemp("padatious")))
        patch.setattr("ovos_workshop.skills.ovos.get_non_properties", shuffled)
        yield request.param


@pytest.fixture(scope="module", params=sorted(SENTENCES))
def booted(request, order):
    minicroft = get_prototype_minicroft(
        [SKILL_ID], lang=request.param,
        extra_pipelines=["ovos-padatious-pipeline-plugin-low"])
    plugins = minicroft.intents.pipeline_plugins
    # padatious trains in the background and answers from a partial set until then
    assert plugins[PADATIOUS].wait_until_trained(timeout=120)
    yield request.param, plugins
    minicroft.stop()


@pytest.mark.parametrize("engine", (M2V, PADATIOUS))
@pytest.mark.parametrize("booted, sentence",
                         [(lang, sentence) for lang in sorted(SENTENCES)
                          for sentence in SENTENCES[lang]],
                         indirect=["booted"])
def test_the_sentence_reaches_a_volume_intent(booted, engine, sentence):
    """``match_low`` refuses a match below the default threshold of the engine."""
    lang, plugins = booted
    message = Message("recognizer_loop:utterance",
                      {"utterances": [sentence], "lang": lang}, {"lang": lang})
    match = plugins[engine].match_low([sentence], lang, message)
    reached = match.match_type.removeprefix(f"{SKILL_ID}:") if match else None
    if reached in KNOWN_GAPS.get((lang, engine, sentence), ()):
        pytest.xfail(f"{ISSUE}: {reached}")
    assert reached in INTENTS
