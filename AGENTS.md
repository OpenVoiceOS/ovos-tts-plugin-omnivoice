# ovos-tts-plugin-omnivoice

OVOS TTS plugin that wraps the OmniVoice zero-shot model (auto voice, voice design, voice cloning).

## Map

| Path | Content |
|---|---|
| `ovos_tts_plugin_omnivoice/__init__.py` | `OmniVoiceTTS`, validator, voice presets, `opm.tts.config` class |
| `ovos_tts_plugin_omnivoice/languages.py` | `OMNIVOICE_LANG_MAP` and `resolve_language` |
| `ovos_tts_plugin_omnivoice/version.py` | version, written by the release workflows |
| `pyproject.toml` | dependencies and the entry points `opm.tts` and `opm.tts.config` |
| `test/test_plugin.py` | unit tests with a mocked model |
| `test/end2end/test_synthesis.py` | real synthesis, skipped unless `OMNIVOICE_E2E=1` |
| `Dockerfile`, `Dockerfile.rocm`, `docker-compose*.yml` | server images, CPU and AMD ROCm |
| `docs/` | user pages and `check_examples.py` |

## Setup and tests

`build-tests.yml` and `coverage.yml` install the `test` extra and run `test/`.
The install includes `torch` and `omnivoice`, because they are dependencies of the package.

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test
```

`lint.yml` runs `ruff check .` and `actionlint`. Check the docs tables with:

```bash
python3 docs/check_examples.py
```

## Rules that tests and workflows enforce

- Regional Arabic tags map to their own variety (`test/test_plugin.py`).
- Each language in `OmniVoiceTTSConfig` has an `auto` voice.
- `ref_audio` selects voice cloning, and no `instruct` goes to the model.
- The `auto` voice sends no `instruct`.
- `OmniVoiceTTSPluginConfig()` returns `OmniVoiceTTSConfig`.
- `license-check.yml` excludes the NVIDIA, CUDA, `orjson` and `soxr` packages from the license audit.

## Notes

- Keep model loading lazy, so that the unit tests need no model weights.
- `opm-check.yml` checks the plugin as type `tts`.
