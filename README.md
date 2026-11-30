# Main Menu — Elyzium

**English** · [Українська](README.uk.md)

Server main menu item: info, rules, ranks, commands, promo codes and shortcuts to other plugins.

## Features
- Server main menu item: info, rules, ranks, commands, promo codes and shortcuts to other plugins.

## Installation
1. Open **Releases** on the right and download **`endstone_main_menu-1.0.0-py3-none-any.whl`** from the latest release.
2. Copy the `.whl` file into the `plugins/` folder of your [Endstone](https://github.com/EndstoneMC/endstone) server.
3. Restart the server. In the console you should see `Enabling main_menu`.

**Requirements:** Endstone 0.11 or newer, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Other Elyzium plugins
- **elyzium-ranks** — optional, enables extra features
- **elyzium-promo** — optional, enables extra features
- **elyzium-territory** — optional, enables extra features
- **elyzium-shops** — optional, enables extra features
- **elyzium-accessories** — optional, enables extra features
- **elyzium-arena** — optional, enables extra features

## Commands
| Command | What it does | Usage |
|---|---|---|
| `/menu` | Server main menu | `/menu` |

## Permissions
| Permission | Gives | Default |
|---|---|---|
| `mainmenu.use` | Open the main menu | everyone |

Grant permissions with any permission plugin (on Elyzium: [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Configuration
The default config is `src/endstone_main_menu/config.toml`; on first start it is copied to `plugins/main_menu/config.toml` in the server folder (edit it there, then restart). Comments in the file are in Ukrainian. Top-level sections/options: `open_item`, `open_cooldown`, `menu`, `info`, `history`, `rules`, `commands`, `staff_help`, `economy`, `promo`, `ranks`.

## Languages
Every text is a lang key `ely.*`: players whose game is in Ukrainian see Ukrainian, everyone else sees English. Server-side texts use the `lang.json` bundled in the wheel. Forms and translatable chat messages are translated by the client, so install the **Elyzium Texts** resource pack from [elyzium-i18n](https://github.com/Maxim6321ua/elyzium-i18n) (without it players see raw keys like `ely.arena.title`).

## Notes
Opens other Elyzium plugins when they are installed; the menu UI look comes from **elyzium-menu-ui**.

## Building from source
```bash
pip install build
python -m build --wheel   # the wheel appears in dist/
```

---
Private repository of Timoxa Craft Studio (TCS). Part of the Elyzium Network plugin set.
