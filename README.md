# Main Menu — Elyzium

Server main menu item: info, rules, ranks, commands, promo codes and shortcuts to other plugins.

> 🇺🇦 Головне меню сервера: інфо, історія, правила, ранги, команди, промокод

Part of the **Elyzium Network** plugin set by Timoxa Craft Studio (Minecraft Bedrock, [Endstone](https://github.com/EndstoneMC/endstone)).

## Features
- see description above

## Install
1. Download `endstone_main_menu-1.0.0-py3-none-any.whl` from the latest **Release** of this repo.
2. Put the `.whl` file into the `plugins/` folder of your Endstone server.
3. Restart the server. The config appears in `plugins/main_menu/config.toml` (the plugin data folder) on first start.

Requirements: Endstone 0.11+, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Works with
- elyzium-ranks (optional, extra features)
- elyzium-promo (optional, extra features)
- elyzium-territory (optional, extra features)
- elyzium-shops (optional, extra features)
- elyzium-accessories (optional, extra features)
- elyzium-arena (optional, extra features)

## Commands
- `/menu`

## Permissions
| Permission | Description | Default |
|---|---|---|
| `mainmenu.use` | Відкриття головного меню | True |

## Languages
Texts are lang keys `ely.*`: Ukrainian for players whose game is in Ukrainian, English for everyone else. Server-side texts come from the bundled `lang.json`; forms and chat texts sent as translatable keys need the **Elyzium Texts** resource pack (repo `elyzium-i18n`, or the `elyzium-leaderboards-pack` RP).
## Notes
Opens other Elyzium plugins when they are installed; the menu UI look comes from **elyzium-menu-ui**.

## Build from source
```bash
pip install build
python -m build --wheel
```
The wheel is written to `dist/`.

---
Private repository of Timoxa Craft Studio. Version 1.0.0.
