#!/usr/bin/env python3
"""Compare the tables and config blocks of the docs with the source files.

Reads the sources as text or as an AST. Imports only the standard library.
Exits 1 on a difference.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "ovos_tts_plugin_omnivoice"
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
BASE_KEYS = {"lang", "voice", "enable_cache"}  # read by ovos-plugin-manager
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE",
           "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]
errors = []


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def compare(what, found, expected):
    print(f"{what}: {len(found)} in the docs, {len(expected)} in the source")
    if found != expected:
        errors.append(f"{what}\n  docs:   {found}\n  source: {expected}")


def rows(page, header):
    """Cells of the table of `page` whose header line starts with `header`."""
    lines = read(page).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


def ticks(cell):
    return re.findall(r"`([^`]*)`", cell)


init = ast.parse(read("ovos_tts_plugin_omnivoice/__init__.py"))
languages = ast.parse((PACKAGE / "languages.py").read_text(encoding="utf-8"))
lang_map = next(ast.literal_eval(n.value) for n in languages.body
                if isinstance(n, ast.Assign) and n.targets[0].id == "OMNIVOICE_LANG_MAP")

# config keys and defaults
config = {}
for node in ast.walk(init):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        default = ast.literal_eval(node.args[1]) if len(node.args) > 1 else None
        config[ast.literal_eval(node.args[0])] = (
            "not set" if default is None
            else json.dumps(default) if isinstance(default, (bool, int))
            else default)
table = {}
for cells in rows("README.md", "| Key | Default |"):
    table[ticks(cells[0])[0]] = ticks(cells[1])[0] if ticks(cells[1]) else cells[1]
compare("README plugin keys", table, config)

# entry point name and keys of every JSON block
pyproject = read("pyproject.toml")
name = re.search(r'\[project\.entry-points\."opm\.tts"\]\n([\w-]+) =', pyproject).group(1)
blocks = 0
for page in PAGES:
    for block in re.findall(r"^```json\n(.*?)^```", page.read_text(encoding="utf-8"), re.S | re.M):
        tts = json.loads(block)["tts"]
        blocks += 1
        if tts.get("module", name) != name or name not in tts:
            errors.append(f"{page.name}: module name is not {name}")
        unknown = set(tts.get(name, {})) - set(config) - BASE_KEYS
        if unknown:
            errors.append(f"{page.name}: unknown keys {sorted(unknown)}")
print(f"JSON config blocks checked: {blocks}")


def canonical(tag):
    parts = tag.split("-")
    return f"{parts[0]}-{parts[1].upper()}" if len(parts) == 2 else tag


# the plugin map
mapped = {}
for cells in rows("docs/languages.md", "| `lang` |"):
    for tag in ticks(cells[0]):
        mapped[tag] = ticks(cells[1])[0]
compare("plugin map", mapped, {canonical(k): v for k, v in lang_map.items()})

# leader languages: exact key, else primary sub-tag, as in resolve_language
leaders = []
for tag in LEADERS:
    key, primary = tag.lower(), tag.lower().split("-")[0]
    entry = key if key in lang_map else primary if primary in lang_map else None
    presets = "yes" if tag in {canonical(k) for k in lang_map} else "no"
    leaders.append([tag, lang_map.get(entry, primary), entry or "none", presets])
found = [[c.strip("`") for c in cells] for cells in rows("docs/languages.md", "| Tag |")]
compare("leader languages", found, leaders)

# voice presets
designs = next(n.value for n in init.body
               if isinstance(n, ast.Assign) and n.targets[0].id == "_DESIGNS")
presets = {ast.literal_eval(c.args[0]): ast.literal_eval(c.args[0]) for c in designs.elts}
presets["auto"] = "none"
found = {ticks(c[0])[0]: c[1].strip("`") for c in rows("docs/voices.md", "| `voice` |")}
compare("voice presets", found, presets)

# values that the Docker files give
docker = read("docs/docker.md")
rocm = re.search(r"^ARG ROCM_INDEX=(\S+)", read("Dockerfile.rocm"), re.M).group(1)
base = re.search(r"^FROM (\S+)", read("Dockerfile"), re.M).group(1)
port = re.search(r"^EXPOSE (\d+)", read("Dockerfile"), re.M).group(1)
entry = " ".join(json.loads(re.search(r"^ENTRYPOINT (.*)$", read("Dockerfile"), re.M).group(1)))
gfx = re.search(r'HSA_OVERRIDE_GFX_VERSION: "([^"]+)"', read("docker-compose.gpu.yml")).group(1)
for value in (f"`{base}`", f"`{port}`", f"`{entry}`", f"Its default is `{rocm}`",
              f"HSA_OVERRIDE_GFX_VERSION={gfx}", f"whl/{rocm}"):
    if value not in docker + read("README.md"):
        errors.append(f"Docker value missing in the docs: {value}")

for error in errors:
    print("DIFFERENCE:", error)
sys.exit(1 if errors else 0)
