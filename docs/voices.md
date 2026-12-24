# Voices

<!-- agent-hint
covers: voice selection order, voice presets, voice design, voice cloning, audio cache
source: ovos_tts_plugin_omnivoice/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: languages.md
-->

This page tells you how to select the speaker of the synthesized audio.

## Selection order

The plugin uses the first of these that applies:

```mermaid
flowchart TD
    A{ref_audio set?} -->|yes| C[voice cloning]
    A -->|no| B{instruct set?}
    B -->|yes| D[voice design with instruct]
    B -->|no| E{female or male,<br/>and the tag is in the plugin map?}
    E -->|yes| F[voice design with the preset]
    E -->|no| G[auto voice]
```

## Presets

A preset is a value of the `voice` key.
It is also the `voice` parameter of a request to the [TTS server](server.md).

| `voice` | `instruct` that the plugin sends |
|---|---|
| `female` | `female` |
| `male` | `male` |
| `auto` | none |

The presets exist for the language tags in the [plugin map](languages.md#the-plugin-map).
For another tag, such as `de-DE`, `female` and `male` give the auto voice ([issue #8](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice/issues/8)).
The `instruct` key works with every tag.

The preset table is `OmniVoiceTTSConfig`:

```python
from ovos_tts_plugin_omnivoice import OmniVoiceTTSConfig

voices = [entry["voice"] for entry in OmniVoiceTTSConfig["ar-SA"]]
# ['female', 'male', 'auto']
```

The entry point `ovos-tts-plugin-omnivoice.config`, in the group `opm.tts.config`, names the class `OmniVoiceTTSPluginConfig`.
A call of that class returns `OmniVoiceTTSConfig`.

## Voice design

Set `instruct` in `mycroft.conf` to describe the speaker. Separate the attributes with commas:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-omnivoice",
    "ovos-tts-plugin-omnivoice": {
      "instruct": "female, low pitch, british accent"
    }
  }
}
```

The [OmniVoice package description](https://pypi.org/project/omnivoice/) lists these attributes:
gender, age, pitch, whisper style, English accent and Chinese dialect.
It states that voice design is trained on Chinese and English data only.
It also states that the result can be unstable for some languages with little data.

## Voice cloning

Set `ref_audio` to a clip of the speaker, and `ref_text` to the words in the clip:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-omnivoice",
    "ovos-tts-plugin-omnivoice": {
      "ref_audio": "/home/ovos/voices/ref.wav",
      "ref_text": "Welcome to the voice assistant."
    }
  }
}
```

The clone applies to every request. The `voice` and `instruct` keys have no effect.

The [OmniVoice package description](https://pypi.org/project/omnivoice/) gives this advice:

- Use a clip of 3 to 10 seconds.
- Use a clip in the language of the text. A clip in another language gives its accent to the speech.
- If you omit `ref_text`, OmniVoice transcribes the clip with a Whisper model.
- Voice cloning is the most stable of the three modes.

That description also prohibits voice cloning without authorization, and voice impersonation.

## Audio cache

`ovos-plugin-manager` caches the audio of each sentence that OVOS or the [TTS server](server.md) asks for.
The cache key holds the plugin, the voice, the language and the sentence.
It does not hold `model`, `num_step`, `speed`, `instruct`, `ref_audio` or `ref_text`.
For a server request without `lang`, the key holds the top-level `lang` of `mycroft.conf`, not the `lang` key of the plugin.

After a change to one of those keys, a cached sentence can play with the earlier settings.
For a server request without `lang`, this is also true after a change to the plugin `lang` key or to `--lang`.
To prevent this, set `enable_cache` to `false`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](languages.md)
