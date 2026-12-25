# ovos-tts-plugin-omnivoice

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example
source: ovos_tts_plugin_omnivoice/__init__.py, ovos_tts_plugin_omnivoice/languages.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://openvoiceos.org) TTS plugin turns text into speech with [OmniVoice](https://github.com/k2-fsa/OmniVoice).
OmniVoice is a zero-shot text-to-speech model from the k2-fsa team.
The pre-trained model `k2-fsa/OmniVoice` is under CC-BY-NC, which does not permit commercial use (see [License](#license)).
Its [package description](https://pypi.org/project/omnivoice/) states that it supports more than 600 languages.

OmniVoice has no fixed list of speakers. The plugin selects a voice in one of three ways:

- **Auto.** The model selects a speaker. This is the default.
- **Voice design.** A text, such as `female`, describes the speaker.
- **Voice cloning.** A short audio clip gives the speaker.

## Install

PyPI has only pre-release versions of the package, so the command allows pre-releases:

```bash
uv pip install --prerelease=allow ovos-tts-plugin-omnivoice
```

Run it in the environment that runs OpenVoiceOS, and restart OpenVoiceOS.

- The install includes `omnivoice`, `torch` and `torchaudio`.
- The plugin requires `ovos-plugin-manager` below 3.0.0.
- The model `k2-fsa/OmniVoice` is several GB. It downloads the first time the plugin loads it.

### CPU or GPU

A GPU is optional. The plugin uses CUDA when `torch` reports it, and the CPU otherwise.

On x86_64 Linux, the default `torch` wheels on PyPI include CUDA libraries of several GB.
To select another build, install `torch` first from the PyTorch index, then install the plugin:

```bash
uv pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
uv pip install --prerelease=allow ovos-tts-plugin-omnivoice
```

| Hardware | Index URL |
|---|---|
| CPU | `https://download.pytorch.org/whl/cpu` |
| AMD GPU (ROCm) | `https://download.pytorch.org/whl/rocm6.2` |
| NVIDIA GPU (CUDA 12.8) | `https://download.pytorch.org/whl/cu128` |

If the `rocm6.2` index has no `torch` wheel for your Python version, use `https://download.pytorch.org/whl/rocm6.3`.

If `torch` is installed, add `--reinstall-package torch --reinstall-package torchaudio` to the first command.

## Configuration

Add this to `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-omnivoice",
    "ovos-tts-plugin-omnivoice": {
      "num_step": 32
    }
  }
}
```

Keys of the plugin, all in the `tts.ovos-tts-plugin-omnivoice` block:

| Key | Default | Effect |
|---|---|---|
| `model` | `k2-fsa/OmniVoice` | Model that the plugin loads. |
| `device` | not set | Torch device. When not set, `cuda:0` if CUDA is available, else `cpu`. |
| `dtype` | not set | Name of a torch dtype. When not set, `float16` on CUDA, else `float32`. |
| `num_step` | `32` | Diffusion steps. `16` is faster. |
| `speed` | not set | Speaking rate. More than 1.0 is faster, less than 1.0 is slower. |
| `ref_audio` | not set | Path of a reference clip. Selects voice cloning. |
| `ref_text` | not set | Transcript of `ref_audio`. |
| `instruct` | not set | Voice design text. Replaces the `voice` preset. |
| `lazy` | `true` | `true` loads the model at the first synthesis. `false` loads it when the plugin starts. |

Keys that the OVOS base class reads:

| Key | Default | Effect |
|---|---|---|
| `lang` | `lang` of the `tts` section, else the top-level `lang` | Language for a request that carries no language. |
| `voice` | `default` | `female`, `male` or `auto`. Any other value gives the auto voice. |
| `enable_cache` | `true` | `false` synthesizes each request, also a repeated one. |

A request from a bus message uses the language of its session, not `lang`.

The `female` and `male` presets work only for the language tags in the [plugin map](docs/languages.md#the-plugin-map).
`fr-FR` and `pt-PT` are not in the map, so these presets give the auto voice there ([issue #8](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice/issues/8)).
Set `instruct` to `female` or `male` for those tags.

## Example

```python
from ovos_tts_plugin_omnivoice import OmniVoiceTTS

tts = OmniVoiceTTS(config={"lang": "ar-SA"})
tts.get_tts("مرحبا", "hello.wav")
```

`get_tts` writes a WAV file and returns `("hello.wav", None)`.
The plugin gives no phoneme timing.

## Documentation

| Page | What you get there |
|---|---|
| [Voices](docs/voices.md) | Auto voice, voice design, voice cloning and the audio cache. |
| [Languages](docs/languages.md) | How a language tag selects an OmniVoice language or variety. |
| [TTS server](docs/server.md) | The plugin behind an HTTP API. |
| [Docker](docs/docker.md) | The container images, on CPU or AMD GPU. |
| [OVOS technical manual: TTS plugins](https://openvoiceos.github.io/beta-technical-manual/tts-plugins/) | How this plugin compares with the other OVOS TTS plugins. |

## Credits

The k2-fsa team makes [OmniVoice](https://github.com/k2-fsa/OmniVoice).
Zhu et al., "OmniVoice: Towards Omnilingual Zero-Shot Text-to-Speech with Diffusion Language Models", [arXiv:2604.00688](https://arxiv.org/abs/2604.00688).

## License

The plugin is [Apache-2.0](LICENSE).
The k2-fsa team licenses the code of OmniVoice under Apache-2.0, and the pre-trained model `k2-fsa/OmniVoice` under CC-BY-NC, which does not permit commercial use.
The [model card](https://huggingface.co/k2-fsa/OmniVoice) states both licenses.
