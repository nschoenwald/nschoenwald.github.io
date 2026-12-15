"""
Builds the site's docs/ folder (gitignored) before `mkdocs build`.

- Copies the hand-written pages from pages/.
- Merges the docs/*.md files of niks-foundry-tweaks and niks-dnd5e-tweaks into one page per dashboard tab
  (docs/tweaks/<page>.md): sections in dashboard order, each feature tagged with the module it comes from.
- Resolves `#anchor` links (and links to the old README anchors) to the page that holds the heading.
- Writes docs/tweaks/go.md: a redirect page for the dashboard's "Read the docs" links (…/tweaks/go/#<anchor>).

Usage: python tools/assemble.py --core <niks-foundry-tweaks> --dnd5e <niks-dnd5e-tweaks> [--strict]
"""
import argparse, json, re, shutil, sys
from pathlib import Path

from pymdownx.slugs import slugify as _slugify

slug = _slugify(case="lower")
ROOT = Path(__file__).resolve().parent.parent

MODULES = {
    "core": {"title": "Nik's Foundry Tweaks", "short": "Foundry Tweaks", "repo": "niks-foundry-tweaks"},
    "dnd5e": {"title": "Nik's DnD5e Tweaks", "short": "DnD5e Tweaks", "repo": "niks-dnd5e-tweaks"},
}

# Feature pages: one per dashboard tab, sections in dashboard order. A section found in a source file but not listed
# here is added at the end (and reported).
FEATURE_PAGES = {
    "ui-visuals": ("UI & Visuals", ["General Interface", "Sheets & Items", "Roll Dialogs", "Chat Log", "Compendiums"]),
    "canvas-tokens": ("Canvas & Tokens", ["Tokens & Token HUD", "Templates & Placement"]),
    "combat-flow": ("Combat Flow", ["Combat Setup & Initiative", "Hit Points, Death & Dying", "Short & Long Rests",
                                    "Encounter End", "Summons, Companions & Leveling"]),
    "rolls-damage": ("Rolls & Damage", ["Attack & Damage Rolls", "Applying Damage & Healing", "Weapon Mastery"]),
    "conditions-effects": ("Conditions & Effects", ["Conditions", "Concentration & Incapacitation",
                                                    "Class Features & Spells", "Active Effects"]),
    "utilities": ("Utilities & Fixes", ["GM Convenience", "Fixes", "Diagnostics"]),
}
# Whole pages: each module's file goes under its own heading.
WHOLE_PAGES = {
    "dashboard": ("Settings Dashboard", {"core": None, "dnd5e": "In Nik's DnD5e Tweaks"}),
    "patches": ("Silent Patches", {"core": "Foundry Core Patches", "dnd5e": "D&D 5e System Patches"}),
    "compatibility": ("Module Compatibility", {"core": "Nik's Foundry Tweaks", "dnd5e": "Nik's DnD5e Tweaks"}),
    "developers": ("For Module Developers", {"core": None}),
}
FEATURE_INTRO = ("Features of both modules, grouped as in the settings dashboard. "
                 "The tag under each name says which module it comes from.")

warnings = []


def warn(msg):
    warnings.append(msg)
    print("WARN", msg, file=sys.stderr)


def read_sections(path):
    """Splits a feature file into {section title: [feature blocks]} (in file order)."""
    sections, cur = {}, None
    for ln in path.read_text().split("\n"):
        if ln.startswith("## "):
            cur = sections.setdefault(ln[3:].strip(), [])
            continue
        if cur is None:
            if ln.strip(): warn(f"{path}: text before the first section is dropped: {ln[:60]!r}")
            continue
        if ln.startswith("### "): cur.append([])
        if cur: cur[-1].append(ln)
        elif ln.strip(): warn(f"{path}: text before the first feature of a section is dropped: {ln[:60]!r}")
    return {s: ["\n".join(b).strip() for b in blocks] for s, blocks in sections.items()}


def tag(mod):
    m = MODULES[mod]
    return f'<span class="nt-module nt-module--{mod}" title="{m["title"]}">{m["short"]}</span>'


def build_feature_page(name, title, order, sources):
    merged = {}
    for mod, folder in sources.items():
        f = folder / "docs" / f"{name}.md"
        if not f.exists(): continue
        for sec, blocks in read_sections(f).items():
            if sec not in order: warn(f"{f}: section {sec!r} isn't in the dashboard order list; added at the end")
            for b in blocks:
                head, _, body = b.partition("\n")
                merged.setdefault(sec, []).append(f"{head}\n\n{tag(mod)}\n\n{body.strip()}".rstrip())
    out = [f"# {title}", FEATURE_INTRO]
    for sec in order + [s for s in merged if s not in order]:
        if sec in merged: out.append(f"## {sec}\n\n" + "\n\n".join(merged[sec]))
    return "\n\n".join(out) + "\n"


def build_whole_page(name, title, heads, sources):
    out = [f"# {title}"]
    for mod, head in heads.items():
        f = sources[mod] / "docs" / f"{name}.md"
        if not f.exists(): continue
        text = f.read_text().strip()
        if head: text = f"## {head}\n\n{text}"  # their own subsections use ###, which fits under it
        out.append(text)
    return "\n\n".join(out) + "\n"


LIST_ITEM = re.compile(r"^( *)([*+-]|\d+\.) ")


def normalize(md):
    """GitHub-flavoured habits the READMEs use, made valid for Python-Markdown: a blank line before a list or table
    that follows a paragraph, and nested list items indented by 4 spaces instead of 2."""
    out, fence = [], False
    for ln in md.split("\n"):
        if ln.startswith("```"): fence = not fence
        if not fence:
            m = LIST_ITEM.match(ln)
            if m and m.group(1): ln = m.group(1) * 2 + ln[len(m.group(1)):]
            starts_block = (m and not m.group(1)) or ln.startswith("|")
            prev = out[-1] if out else ""
            if ln.startswith("|"): prev_same = prev.startswith("|")
            else: prev_same = bool(LIST_ITEM.match(prev)) or prev.startswith(" ")
            if starts_block and prev.strip() and not prev_same and not prev.startswith("#"):
                out.append("")
        out.append(ln)
    return "\n".join(out)


def heading_anchors(md):
    """Anchors of a page's headings, deduplicated like Python-Markdown's toc (suffix _1, _2…)."""
    seen, out, fence = set(), [], False
    for ln in md.split("\n"):
        if ln.startswith("```"): fence = not fence
        if fence: continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", ln)
        if not m: continue
        a = slug(m.group(2), "-")
        base, i = a, 1
        while a in seen: a = f"{base}_{i}"; i += 1
        seen.add(a); out.append(a)
    return out


README_LINK = re.compile(r"https://github\.com/nschoenwald/(niks-foundry-tweaks|niks-dnd5e-tweaks)#([^)\s\"]*)")


def resolve_links(pages, anchor_page):
    for name in pages:
        def fix(m):
            text, target = m.group(1), m.group(2)
            if target.startswith("#"): anchor = target[1:]
            else:
                rm = README_LINK.fullmatch(target)
                if not rm: return m.group(0)
                anchor = rm.group(2)
            anchor = anchor.replace("️", "")
            page = anchor_page.get(anchor)
            if page is None:
                warn(f"tweaks/{name}.md: link to unknown anchor #{anchor}")
                return m.group(0)
            href = f"#{anchor}" if page == name else f"{page}.md#{anchor}"
            return f"[{text}]({href})"
        pages[name] = re.sub(r"\[([^\]]*)\]\(([^)\s]+)\)", fix, pages[name])
        pages[name] = pages[name].replace("](LICENSE)", "](https://github.com/nschoenwald/niks-foundry-tweaks/blob/main/LICENSE)")


GO_PAGE = """---
search:
  exclude: true
hide:
  - navigation
  - toc
---

# Opening the docs…

<script>
(() => {
  const pages = %s;
  const anchor = decodeURIComponent(location.hash.slice(1)).replace(/\\ufe0f/g, "");
  const page = pages[anchor];
  if (page) location.replace(`../${page}/#${anchor}`);
  else location.replace(`../${anchor ? `?q=${encodeURIComponent(anchor.replace(/-+/g, " "))}` : ""}`);
})();
</script>

If nothing happens, open the [overview of Nik's Tweaks](index.md).
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", type=Path, required=True)
    ap.add_argument("--dnd5e", type=Path, required=True)
    ap.add_argument("--strict", action="store_true", help="exit with an error when there are warnings")
    args = ap.parse_args()
    sources = {"core": args.core, "dnd5e": args.dnd5e}

    docs = ROOT / "docs"
    if docs.exists(): shutil.rmtree(docs)
    shutil.copytree(ROOT / "pages", docs)
    (docs / "tweaks").mkdir(exist_ok=True)

    pages = {}
    for name, (title, order) in FEATURE_PAGES.items():
        pages[name] = build_feature_page(name, title, order, sources)
    for name, (title, heads) in WHOLE_PAGES.items():
        pages[name] = build_whole_page(name, title, heads, sources)

    for mod, folder in sources.items():
        known = set(FEATURE_PAGES) | {n for n, (_, h) in WHOLE_PAGES.items() if mod in h}
        for f in (folder / "docs").glob("*.md"):
            if f.stem not in known: warn(f"{f}: no page uses this file")

    anchor_page = {}
    for name, md in pages.items():
        for a in heading_anchors(md):
            if a in anchor_page and anchor_page[a] != name:
                warn(f"anchor #{a} is on tweaks/{anchor_page[a]}.md and tweaks/{name}.md; links go to the first")
                continue
            anchor_page.setdefault(a, name)
    resolve_links(pages, anchor_page)

    for name, md in pages.items():
        (docs / "tweaks" / f"{name}.md").write_text(normalize(md))
    (docs / "tweaks" / "go.md").write_text(GO_PAGE % json.dumps(anchor_page, sort_keys=True))
    (docs / "tweaks" / "anchors.json").write_text(json.dumps(anchor_page, indent=1, sort_keys=True) + "\n")

    print(f"Built {len(pages)} Tweaks pages, {len(anchor_page)} anchors, {len(warnings)} warnings.")
    if args.strict and warnings: sys.exit(1)


if __name__ == "__main__":
    main()
