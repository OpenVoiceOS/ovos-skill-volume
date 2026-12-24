"""A verb of direction with a target sets the volume, and with a step it changes it.

"Turn the volume up to 70" sets 70. "Turn the volume up by 10" adds 10.
"""
import pytest
from ovos_bus_client.message import Message
from ovoscope.routing import get_prototype_minicroft

SKILL_ID = "ovos-skill-volume.openvoiceos"
ENGINES = ("ovos-m2v-prototype-pipeline", "ovos-padatious-pipeline-plugin")
INTENTS = ("change_volume", "change_volume", "increase_volume", "less_volume")
# up to 70, down to 30, up by 10, down by 10
SENTENCES = {
    "ca-ES": ("apuja el volum al 70", "abaixa el volum al 30",
              "apuja el volum un 10 per cent", "abaixa el volum un 10 per cent"),
    "da-DK": ("skru lydstyrken op til 70", "skru lydstyrken ned til 30",
              "skru lydstyrken op med 10", "skru lydstyrken ned med 10"),
    "de-DE": ("erhöhe die Lautstärke auf 70", "reduziere die Lautstärke auf 30",
              "erhöhe die Lautstärke um 10", "reduziere die Lautstärke um 10"),
    "en-US": ("turn the volume up to 70", "turn the volume down to 30",
              "turn the volume up by 10", "turn the volume down by 10"),
    "es-CO": ("sube el volumen al 70", "baja el volumen al 30",
              "sube el volumen un 10 por ciento", "baja el volumen un 10 por ciento"),
    "es-ES": ("sube el volumen al 70", "baja el volumen al 30",
              "sube el volumen un 10 por ciento", "baja el volumen un 10 por ciento"),
    "fr-FR": ("monte le volume à 70", "baisse le volume à 30",
              "monte le volume de 10", "baisse le volume de 10"),
    "gl-ES": ("sobe o volume ao 70", "baixa o volume ao 30",
              "sobe o volume un 10 por cento", "baixa o volume un 10 por cento"),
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
              "sobe o volume em 10", "baixa o volume em 10"),
    "ru-RU": ("увеличь громкость до 70", "уменьши громкость до 30",
              "увеличь громкость на 10", "уменьши громкость на 10"),
    "sv-SE": ("höj volymen till 70", "sänk volymen till 30",
              "höj volymen med 10", "sänk volymen med 10"),
}


@pytest.fixture(scope="module", params=sorted(SENTENCES))
def booted(request):
    minicroft = get_prototype_minicroft(
        [SKILL_ID], lang=request.param,
        extra_pipelines=["ovos-padatious-pipeline-plugin-low"])
    plugins = minicroft.intents.pipeline_plugins
    # padatious trains in the background and answers from a partial set until then
    assert plugins["ovos-padatious-pipeline-plugin"].wait_until_trained(timeout=120)
    yield request.param, plugins
    minicroft.stop()


@pytest.mark.parametrize("engine", ENGINES)
def test_the_sentence_reaches_its_intent(booted, engine):
    """``match_low`` refuses a match below the default threshold of the engine."""
    lang, plugins = booted
    reached = []
    for sentence in SENTENCES[lang]:
        message = Message("recognizer_loop:utterance",
                          {"utterances": [sentence], "lang": lang}, {"lang": lang})
        match = plugins[engine].match_low([sentence], lang, message)
        reached.append((sentence, match.match_type if match else None))
    assert reached == [(sentence, f"{SKILL_ID}:{intent}")
                       for sentence, intent in zip(SENTENCES[lang], INTENTS)]


# wordings that the 2000 sentences of the m2v prototype leave no room to list in full
REPHRASED = {
    "pt-PT": ("altera o volume em 40", "altera o volume no 40", "podes alterar o volume em 40",
              "alterar o volume no 40", "mete o volume no 40", "volume nos 40 por cento"),
    "sv-SE": ("ändra ljudet på volymen till 50", "ställ in ljudet på volymen till 50",
              "gör ljudet på volymen till 50", "ändra ljudet på volymen 50"),
}


@pytest.mark.parametrize("engine", ENGINES)
def test_a_rephrased_target_sets_the_volume(booted, engine):
    lang, plugins = booted
    reached = []
    for sentence in REPHRASED.get(lang, ()):
        message = Message("recognizer_loop:utterance",
                          {"utterances": [sentence], "lang": lang}, {"lang": lang})
        match = plugins[engine].match_low([sentence], lang, message)
        reached.append((sentence, match.match_type if match else None))
    assert reached == [(sentence, f"{SKILL_ID}:change_volume")
                       for sentence in REPHRASED.get(lang, ())]
