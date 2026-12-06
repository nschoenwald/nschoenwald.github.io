# Nik's Tweaks

Quality-of-life tweaks, automation and fixes for Foundry VTT, in two modules that share one settings dashboard:

* **[Nik's Foundry Tweaks](https://github.com/nschoenwald/niks-foundry-tweaks)** works in any game system. It holds the
  system-independent features and the settings dashboard.
* **[Nik's DnD5e Tweaks](https://github.com/nschoenwald/niks-dnd5e-tweaks)** adds the D&D 5e features: rules
  automation, chat cards, templates, combat flow and more. It needs Nik's Foundry Tweaks.

Every feature can be turned on or off on its own. The GM sets them for the world; players can turn many of them off, or
adjust them, for their own screen.

## Where to find what

The pages follow the tabs of the [settings dashboard](dashboard.md). Each feature says which module it comes from.

| Page | What's in it |
|---|---|
| [UI & Visuals](ui-visuals.md) | Sidebar, sheets, roll dialogs, chat log and chat cards, compendiums |
| [Canvas & Tokens](canvas-tokens.md) | Tokens and the Token HUD, templates, summoning and teleport placement |
| [Combat Flow](combat-flow.md) | Initiative, hit points, death and dying, end of the encounter, summons and companions |
| [Rolls & Damage](rolls-damage.md) | Attack and damage rolls, applying damage and healing, weapon mastery |
| [Conditions & Effects](conditions-effects.md) | Conditions, concentration, class features and spells, active effects |
| [Utilities & Fixes](utilities.md) | GM helpers, fixes you can switch, Debug Mode |
| [Silent Patches](patches.md) | Always-on fixes for bugs in Foundry and the D&D 5e system |
| [Module Compatibility](compatibility.md) | How the modules work with midi-qol and other modules |
| [For Module Developers](developers.md) | Adding your own module's settings to the dashboard, and the API |

Use the search at the top to find a feature by name or by what it does.

## Requirements

| | Nik's Foundry Tweaks | Nik's DnD5e Tweaks |
|---|---|---|
| Foundry VTT | 14.371 or later (version 14) | 14.371 or later (version 14) |
| Game system | Any | D&D 5e 6.1.2 or later (6.1.x) |
| Other modules | None | Nik's Foundry Tweaks (Foundry installs it along with it) |

## Installation

Search for **Nik's Foundry Tweaks** or **Nik's DnD5e Tweaks** under *Add-on Modules → Install Module* in Foundry's
setup screen, or paste a manifest URL into the **Manifest URL** field:

```
https://github.com/nschoenwald/niks-foundry-tweaks/releases/latest/download/module.json
```

```
https://github.com/nschoenwald/niks-dnd5e-tweaks/releases/latest/download/module.json
```

## Languages

🇬🇧 English · 🇩🇪 Deutsch · 🇫🇷 Français (thanks Kameleau). Translations into other languages by native speakers are
welcome as an issue or pull request.

D&D 5e features are recognized by the item's identifier, which is the same in every language, so automation works with
translated items. Where an item has no identifier, its English name is used as a fallback; translated names aren't.

## Changes

Each module's changelog lists what changed in every version:
[Nik's Foundry Tweaks](https://github.com/nschoenwald/niks-foundry-tweaks/blob/main/CHANGELOG.md) ·
[Nik's DnD5e Tweaks](https://github.com/nschoenwald/niks-dnd5e-tweaks/blob/main/CHANGELOG.md)
