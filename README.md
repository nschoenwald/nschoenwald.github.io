# Modules by Nik

Source of [nschoenwald.github.io](https://nschoenwald.github.io/): the list of Nik's Foundry VTT modules and the docs of
Nik's Tweaks ([Nik's Foundry Tweaks](https://github.com/nschoenwald/niks-foundry-tweaks) and
[Nik's DnD5e Tweaks](https://github.com/nschoenwald/niks-dnd5e-tweaks)).

The Tweaks pages are written in the two module repos (`docs/*.md`) and merged here by `tools/assemble.py` when the site
is built. To fix a feature's description, edit it there.

## Build locally

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/assemble.py --core ../niks-foundry-tweaks --dnd5e ../niks-dnd5e-tweaks --strict
.venv/bin/mkdocs serve
```
