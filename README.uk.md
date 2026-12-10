# Головне меню — Elyzium

[English](README.md) · **Українська**

Предмет головного меню: інфо, правила, ранги, команди, промокоди і переходи в інші плагіни.

## Можливості
- Предмет головного меню: інфо, правила, ранги, команди, промокоди і переходи в інші плагіни.

## Встановлення
1. Відкрийте **Releases** праворуч і завантажте **`endstone_main_menu-1.0.0-py3-none-any.whl`** з останнього релізу.
2. Скопіюйте файл `.whl` у папку `plugins/` вашого сервера [Endstone](https://github.com/EndstoneMC/endstone).
3. Перезапустіть сервер. У консолі має з’явитися `Enabling main_menu`.

**Вимоги:** Endstone 0.11 або новіший, Bedrock Dedicated Server 1.26.60+, Python 3.10+.

### Інші плагіни Elyzium
- **elyzium-ranks** — необов’язково, дає додаткові можливості
- **elyzium-promo** — необов’язково, дає додаткові можливості
- **elyzium-territory** — необов’язково, дає додаткові можливості
- **elyzium-shops** — необов’язково, дає додаткові можливості
- **elyzium-accessories** — необов’язково, дає додаткові можливості
- **elyzium-arena** — необов’язково, дає додаткові можливості

## Команди
| Команда | Що робить | Використання |
|---|---|---|
| `/menu` | Головне меню сервера | `/menu` |

## Дозволи
| Дозвіл | Що дає | За замовчуванням |
|---|---|---|
| `mainmenu.use` | Відкриття головного меню | усі |

Дозволи видаються будь-яким плагіном дозволів (на Elyzium — [elyzium-ranks](https://github.com/Maxim6321ua/elyzium-ranks), `/rank`).

## Налаштування
Стандартний конфіг — `src/endstone_main_menu/config.toml`; під час першого запуску він копіюється в `plugins/main_menu/config.toml` у папці сервера (правити там, потім перезапуск). Розділи/опції верхнього рівня: `open_item`, `open_cooldown`, `menu`, `info`, `history`, `rules`, `commands`, `staff_help`, `economy`, `promo`, `ranks`.

## Мови
Усі тексти — ключі `ely.*`: гравець з українською мовою гри бачить українську, решта — англійську. Серверні тексти беруться з `lang.json`, вшитого у wheel. Форми й перекладні повідомлення чату перекладає клієнт, тож встановіть пак ресурсів **Elyzium Texts** з [elyzium-i18n](https://github.com/Maxim6321ua/elyzium-i18n) (без нього гравці бачитимуть сирі ключі на кшталт `ely.arena.title`).

## Примітки
Відкриває інші плагіни Elyzium, якщо вони встановлені; вигляд меню дає **elyzium-menu-ui**.

## Збірка з вихідників
```bash
pip install build
python -m build --wheel   # wheel з’явиться в dist/
```

---

## 💬 Спільнота

Бета-збірки, баг-репорти та голосування за нові функції:

[![Discord](https://discord.com/api/guilds/1461404933600444530/widget.png?style=banner2)](https://discord.gg/xTBa3JYG8n) [![Telegram](https://timoxacraft.com/live/telegram.png)](https://t.me/addonsmaxim)

[![YouTube](https://timoxacraft.com/live/youtube.png)](https://www.youtube.com/@TimoxaCraftStudio) [![TikTok](https://timoxacraft.com/live/tiktok.png)](https://www.tiktok.com/@timoxacraftstudio)

[![Website](https://timoxacraft.com/live/site.png)](https://timoxacraft.com)

Знайшли баг або маєте ідею? Напишіть нам — оновлення виходять завдяки вашим відгукам.

Створено **Timoxa Craft Studio (TCS)** · частина набору плагінів Elyzium Network.
