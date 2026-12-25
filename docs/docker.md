# Docker

<!-- agent-hint
covers: container images, tags, run commands, model volume, AMD ROCm GPU image
source: Dockerfile, Dockerfile.rocm, docker-compose.yml, docker-compose.gpu.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: server.md
-->

This page tells you how to run the plugin as an [ovos-tts-server](server.md) container.

## Images

`.github/workflows/docker.yml` builds the images and pushes them to `ghcr.io/openvoiceos/ovos-tts-plugin-omnivoice`.

| Trigger | CPU tag | ROCm tag |
|---|---|---|
| Push to `dev` | `dev` | `dev-rocm` |
| Push to `master` | `latest` | `latest-rocm` |
| Push of a version git tag | the git tag | the git tag with `-rocm` |

Each pushed build also has a tag `sha-<commit>`, with `-rocm` for the ROCm image.
The `latest` tag comes only from the `master` branch.
The examples use `dev`, which follows the `dev` branch.

## What is in an image

| Part | Content |
|---|---|
| Base | `python:3.11-slim` |
| System packages | `libsndfile1`, `git`, `build-essential` |
| Python packages | the plugin from the checkout, `ovos-tts-server`, `torch` and `torchaudio` |
| User | `ovos` (uid 1000) |
| Port | `9666` |
| Command | `ovos-tts-server --engine ovos-tts-plugin-omnivoice --cache` |

The image does not hold the model. The model is several GB and downloads on first use.
Mount a volume on `/home/ovos/.cache` to keep it.

## Run the CPU image

The server runs as the user `ovos`, and the `Dockerfile` does not create `/home/ovos/.cache`.
Give the volume to that user before the first start:

```bash
docker run --rm --user root --entrypoint chown \
  -v omnivoice-cache:/home/ovos/.cache \
  ghcr.io/openvoiceos/ovos-tts-plugin-omnivoice:dev -R ovos:ovos /home/ovos/.cache
```

Then start the server:

```bash
docker run -p 9666:9666 -v omnivoice-cache:/home/ovos/.cache \
  ghcr.io/openvoiceos/ovos-tts-plugin-omnivoice:dev
```

[TTS server](server.md#request-audio) shows the requests.

To select the language and the voice, mount a [`mycroft.conf`](server.md#configuration):

```bash
docker run -p 9666:9666 \
  -v omnivoice-cache:/home/ovos/.cache \
  -v "$PWD/mycroft.conf:/home/ovos/.config/mycroft/mycroft.conf:ro" \
  ghcr.io/openvoiceos/ovos-tts-plugin-omnivoice:dev
```

## Docker Compose

`docker-compose.yml` names the `latest` tag. Before you start, do one of these steps:

- To use the image of the `dev` branch, change the tag to `dev`. Then omit the `docker compose build` command.
- To build the image from your checkout, uncomment `build: .` in that file.

Then give the Compose volume to the `ovos` user, and start the service:

```bash
docker compose build
docker compose run --rm --user root --entrypoint chown omnivoice-tts -R ovos:ovos /home/ovos/.cache
docker compose up -d
```

The service restarts unless you stop it. Its health check calls `/status`.

## Run on an AMD GPU

The ROCm image takes `torch` and `torchaudio` from the ROCm index of PyTorch.
ROCm builds of `torch` report the GPU through the CUDA API, so the plugin selects the GPU and `float16`.

`docker-compose.gpu.yml` uses the `dev-rocm` tag and passes the GPU to the container.

That file names the `video` and `render` groups. Docker looks up these names in the image, not on the host.
Before you start, replace both names in `group_add` with the numeric group IDs from your host.
`getent group video render` shows the IDs.

Give the Compose volume to the `ovos` user, then start the service:

```bash
docker compose -f docker-compose.yml -f docker-compose.gpu.yml run --rm --user root \
  --entrypoint chown omnivoice-tts -R ovos:ovos /home/ovos/.cache
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
```

The same settings for `docker run`:

```bash
docker run -p 9666:9666 \
  --device /dev/kfd --device /dev/dri \
  --group-add "$(getent group render | cut -d: -f3)" \
  --group-add "$(getent group video | cut -d: -f3)" \
  --security-opt seccomp=unconfined --ipc host \
  -e HSA_OVERRIDE_GFX_VERSION=11.0.0 \
  -v omnivoice-cache:/home/ovos/.cache \
  ghcr.io/openvoiceos/ovos-tts-plugin-omnivoice:dev-rocm
```

### HSA_OVERRIDE_GFX_VERSION

ROCm builds of `torch` hold kernels only for some GPU targets.
The value `11.0.0` makes a card present itself as `gfx1100`.
The compose file sets it for the RX 7600 (`gfx1102`).
Change it to match your card, or remove it for a card that ROCm supports.

To check that `torch` sees the GPU:

```bash
docker exec <container> python -c \
  "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

### Build the ROCm image

```bash
docker build -f Dockerfile.rocm -t ovos-tts-plugin-omnivoice:rocm .
```

The build argument `ROCM_INDEX` selects the wheel index. Its default is `rocm6.2`.
For another build, add `--build-arg ROCM_INDEX=rocm6.3`.

---
[← Prev](server.md) · [Home](index.md)
