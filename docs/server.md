# TTS server

<!-- agent-hint
covers: the plugin behind ovos-tts-server, server flags, requests, configuration that the server reads
source: ovos_tts_plugin_omnivoice/__init__.py, Dockerfile, docker-compose.yml
generated: no
verify: python3 docs/check_examples.py
see: docker.md
-->

This page tells you how to serve the plugin over HTTP with [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server).

## Start the server

```bash
uv pip install --prerelease=allow ovos-tts-server ovos-tts-plugin-omnivoice
ovos-tts-server --engine ovos-tts-plugin-omnivoice --cache
```

| Flag | Default | Effect |
|---|---|---|
| `--engine` | none | TTS plugin to serve. |
| `--host` | `0.0.0.0` | Address to listen on. Use `127.0.0.1` for the local machine only. |
| `--port` | `9666` | Port to listen on. |
| `--cache` | off | Keep the [audio cache](voices.md#audio-cache) after a restart. |
| `--lang` | not set | Language of the plugin. Replaces the `lang` key. |

## Request audio

```bash
curl -G http://localhost:9666/v2/synthesize \
  --data-urlencode "utterance=hello there" --data-urlencode "lang=en" -o en.wav

curl -G http://localhost:9666/v2/synthesize \
  --data-urlencode "utterance=مرحبا" --data-urlencode "lang=ar-SA" -o najdi.wav

curl http://localhost:9666/status
```

The plugin accepts two parameters for each request: `lang` and `voice`.
[Languages](languages.md) shows what a `lang` value selects.

## Configuration

The server reads the `tts.ovos-tts-plugin-omnivoice` block of `mycroft.conf`.
A key that you put directly in `tts` does not reach the plugin.

```json
{
  "tts": {
    "ovos-tts-plugin-omnivoice": {
      "lang": "ar-SA",
      "voice": "female"
    }
  }
}
```

---
[← Prev](languages.md) · [Home](index.md) · [Next →](docker.md)
