# Languages

<!-- agent-hint
covers: mapping from a BCP-47 tag to an OmniVoice language_id, leader languages, Arabic varieties
source: ovos_tts_plugin_omnivoice/languages.py, ovos_tts_plugin_omnivoice/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md
-->

This page tells you which language the plugin asks OmniVoice for, from the language tag of a request.

## How a tag resolves

The plugin changes the tag to lower case and changes `_` to `-`. Then:

1. A tag in the plugin map gives its `language_id`. For example, `ar-SA` gives `ars`.
2. Else, a primary sub-tag in the map gives the `language_id` of that sub-tag. For example, `ar-ZZ` gives `arb`.
3. Else, the model receives the primary sub-tag. For example, `nl-NL` gives `nl`.

A request with an empty tag uses the configured `lang`.
For step 3, the model decides whether it knows the code.

## Leader languages

| Tag | `language_id` sent | Map entry used | `female` and `male` presets |
|---|---|---|---|
| `pt-PT` | `pt` | `pt` | no |
| `pt-BR` | `pt` | `pt` | no |
| `es-CO` | `es` | `es` | no |
| `fr-FR` | `fr` | `fr` | no |
| `it-IT` | `it` | `it` | no |
| `de-DE` | `de` | `de` | no |
| `nl-NL` | `nl` | none | no |
| `da-DK` | `da` | none | no |
| `kab` | `kab` | none | no |
| `hi-IN` | `hi` | `hi` | no |
| `bn-IN` | `bn` | none | no |
| `mwr` | `mwr` | none | no |

OmniVoice does not support `mwr`: the code is not in its [language list](https://github.com/k2-fsa/OmniVoice/blob/master/docs/languages.md). The model then synthesizes without a language.

For a tag without presets ([issue #8](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice/issues/8)), set [`instruct`](voices.md#voice-design) to describe the speaker.

## The plugin map

The `available_languages` property of the plugin returns these tags in lower case.

| `lang` | `language_id` | Language or variety |
|---|---|---|
| `ar` | `arb` | Modern Standard Arabic |
| `ar-AE`, `ar-KW`, `ar-QA`, `ar-BH` | `afb` | Gulf Arabic |
| `ar-DZ` | `arq` | Algerian Arabic |
| `ar-EG` | `arz` | Egyptian Arabic |
| `ar-IQ` | `acm` | Mesopotamian Arabic |
| `ar-LB`, `ar-SY`, `ar-JO`, `ar-PS` | `apc` | Levantine Arabic |
| `ar-LY` | `ayl` | Libyan Arabic |
| `ar-MA` | `ary` | Moroccan Arabic (Darija) |
| `ar-OM` | `acx` | Omani Arabic |
| `ar-SA` | `ars` | Najdi Arabic |
| `ar-SD` | `apd` | Sudanese Arabic |
| `ar-TD` | `shu` | Chadian Arabic |
| `ar-TN` | `aeb` | Tunisian Arabic |
| `de` | `de` | German |
| `en`, `en-US`, `en-GB` | `en` | English |
| `es` | `es` | Spanish |
| `fa` | `fa` | Persian |
| `fr` | `fr` | French |
| `hi` | `hi` | Hindi |
| `it` | `it` | Italian |
| `ja` | `ja` | Japanese |
| `ko` | `ko` | Korean |
| `pt` | `pt` | Portuguese |
| `ru` | `ru` | Russian |
| `tr` | `tr` | Turkish |
| `ur` | `ur` | Urdu |
| `zh`, `zh-CN` | `zh` | Chinese |

---
[← Prev](voices.md) · [Home](index.md) · [Next →](server.md)
