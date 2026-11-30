import json
import time

from endstone import Player
from endstone.command import Command, CommandSender
from endstone.event import (
    PlayerDeathEvent,
    PlayerDropItemEvent,
    PlayerInteractEvent,
    PlayerJoinEvent,
    PlayerQuitEvent,
    PlayerRespawnEvent,
    event_handler,
)
from endstone.form import ActionForm, ModalForm, TextInput
from .i18n import T
from endstone.inventory import ItemStack
from endstone.nbt import CompoundTag, StringTag
from endstone.plugin import Plugin

__all__ = ["MainMenuPlugin"]

ICON_BACK = "textures/items/arrow"
MENU_ITEM = "ilusium:main_menu"
MENU_SLOT = 4
MENU_MARK = "§0menu"



HINT_AGAIN = 30.0

# Іконки-мечі рангів (можна перекрити в config.toml: [ranks.<id>] icon = "textures/items/...")
RANK_ICONS = {
    "player": "textures/items/wood_sword",
    "gladiator": "textures/items/stone_sword",
    "content_maker": "textures/items/book_writable",
    "champion": "textures/items/iron_sword",
    "legend": "textures/items/diamond_sword",
    "king": "textures/items/netherite_sword",
    "moderator": "textures/items/gold_sword",
    "developer": "textures/items/netherite_sword",
}


class MainMenuPlugin(Plugin):
    prefix = "MainMenu"
    api_version = "0.11"
    soft_depend = ["ranks", "promo", "territory", "shops", "accessories", "arena"]

    commands = {
        "menu": {
            "description": "ely.cmd.menu",
            "usages": ["/menu"],
            "permissions": ["mainmenu.use"],
        }
    }

    permissions = {
        "mainmenu.use": {
            "description": "Відкриття головного меню",
            "default": True,
        }
    }

    def on_enable(self) -> None:
        self.save_default_config()
        self.cfg = self.config
        self.open_item = MENU_ITEM
        self.cooldown = float(self.cfg.get("open_cooldown", 1.0))
        self._last_open: dict[str, float] = {}
        self._placed: dict[str, float] = {}
        self._slot_hint: dict[str, float] = {}
        self.register_events(self)
        self.get_command("menu").executor = self
        self.server.scheduler.run_task(self, self._keep_menus, delay=60, period=100)

    # ---- helpers ----

    def section(self, name: str) -> dict:
        return dict(self.cfg.get(name) or {})

    def ranks_plugin(self):
        try:
            return self.server.plugin_manager.get_plugin("ranks")
        except Exception:
            return None

    # ---- events / command ----

    @event_handler
    def on_interact(self, event: PlayerInteractEvent) -> None:
        if event.action not in (PlayerInteractEvent.RIGHT_CLICK_AIR, PlayerInteractEvent.RIGHT_CLICK_BLOCK):
            return
        item = event.item
        if not self._is_menu(item):
            return
        player = event.player
        now = time.monotonic()
        key = str(player.unique_id)
        if now - self._last_open.get(key, 0.0) < self.cooldown:
            return
        self._last_open[key] = now
        event.cancel()
        self.open_main(player)

    @event_handler
    def on_quit(self, event: PlayerQuitEvent) -> None:
        key = str(event.player.unique_id)
        self._last_open.pop(key, None)
        self._placed.pop(key, None)
        self._slot_hint.pop(key, None)

    @event_handler
    def on_join(self, event: PlayerJoinEvent) -> None:
        player = event.player
        self.server.scheduler.run_task(self, lambda: self._ensure_menu(player), delay=20)

    @event_handler
    def on_respawn(self, event: PlayerRespawnEvent) -> None:
        player = event.player
        self.server.scheduler.run_task(self, lambda: self._ensure_menu(player), delay=5)

    @event_handler
    def on_drop(self, event: PlayerDropItemEvent) -> None:
        if self._is_menu(event.item):
            event.cancel()

    @event_handler
    def on_death(self, event: PlayerDeathEvent) -> None:
        player = event.player
        try:
            location = player.location
            dimension = location.dimension
            x, y, z = location.x, location.y, location.z
        except Exception:
            return

        def sweep() -> None:
            self._sweep_drops(dimension, x, y, z)

        self.server.scheduler.run_task(self, sweep, delay=2)

    def _keep_menus(self) -> None:
        for player in list(self.server.online_players):
            try:
                self._ensure_menu(player)
            except Exception:
                self.logger.exception("Не вдалося повернути предмет меню")

    def _is_menu(self, item) -> bool:
        if item is None:
            return False
        text = _item_id(item).lower()
        if "main_menu" in text or text == self.open_item:
            return True
        try:
            meta = item.item_meta
            lore = [str(line) for line in (meta.lore or [])]
            if MENU_MARK in lore:
                return True
            name = str(meta.display_name or "")
        except Exception:
            return False
        return "Меню" in name or "меню" in name.lower()

    def _menu_item(self) -> ItemStack:
        item = ItemStack(self.open_item, 1)
        try:
            meta = item.item_meta
            meta.lore = [MENU_MARK]
            item.set_item_meta(meta)
        except Exception:
            self.logger.exception("Не вдалося підписати предмет меню")
        _lock_in_inventory(item)
        return item

    def _slot_item(self, inventory, index: int):
        try:
            return inventory.get_item(index)
        except Exception:
            return None

    def _ensure_menu(self, player: Player) -> None:
        """Ставить меню в 5-й слот хотбару. Зайнятий слот не перезаписує."""
        try:
            if not player.is_valid:
                return
        except Exception:
            return
        key = str(player.unique_id)
        inventory = player.inventory
        try:
            if inventory.size <= MENU_SLOT:
                return
        except Exception:
            return
        slot = self._slot_item(inventory, MENU_SLOT)
        try:
            held = inventory.held_item_slot == MENU_SLOT and self._is_menu(inventory.item_in_main_hand)
        except Exception:
            held = False
        in_slot = self._is_menu(slot) or held
        elsewhere = False
        try:
            if not in_slot and inventory.held_item_slot != MENU_SLOT and self._is_menu(inventory.item_in_main_hand):
                elsewhere = True
        except Exception:
            pass
        try:
            for index in range(inventory.size):
                if index == MENU_SLOT:
                    continue
                if self._is_menu(self._slot_item(inventory, index)):
                    elsewhere = True
                    break
        except Exception:
            return
        if in_slot:
            if elsewhere:
                self._clear_other_menus(inventory)
            self._lock_existing(inventory, MENU_SLOT)
            self._slot_hint.pop(key, None)
            return
        if _is_empty(slot):
            if time.monotonic() - self._placed.get(key, 0.0) < 5.0:
                return
            if elsewhere:
                self._clear_other_menus(inventory)
            try:
                inventory.set_item(MENU_SLOT, self._menu_item())
            except Exception:
                self.logger.exception("Не вдалося поставити предмет меню")
                return
            self._placed[key] = time.monotonic()
            self._slot_hint.pop(key, None)
            return
        if elsewhere:
            # Меню має бути саме в 5-му слоті: прибираємо копії з інших місць.
            self._clear_other_menus(inventory)
        # 5-й слот зайнятий чимось іншим: косметичні копії прибираємо,
        # решту переносимо у вільний слот, щоб меню завжди стояло на місці.
        if self._clear_blocker(inventory, MENU_SLOT):
            try:
                inventory.set_item(MENU_SLOT, self._menu_item())
            except Exception:
                self.logger.exception("Не вдалося поставити предмет меню")
                return
            self._placed[key] = time.monotonic()
            self._slot_hint.pop(key, None)
            return
        now = time.monotonic()
        if now - self._slot_hint.get(key, 0.0) < HINT_AGAIN:
            return
        self._slot_hint[key] = now
        player.send_message(T("ely.menu.slot_hint"))

    def _lock_existing(self, inventory, only: int | None) -> None:
        indexes = range(inventory.size) if only is None else (only,)
        for index in indexes:
            item = self._slot_item(inventory, index)
            if not self._is_menu(item):
                continue
            try:
                if "item_lock" in item.nbt:
                    continue
            except Exception:
                continue
            _lock_in_inventory(item)
            try:
                inventory.set_item(index, item)
            except Exception:
                self.logger.exception("Не вдалося заблокувати предмет меню")

    def _clear_other_menus(self, inventory) -> None:
        for index in range(inventory.size):
            if index == MENU_SLOT:
                continue
            if not self._is_menu(self._slot_item(inventory, index)):
                continue
            try:
                inventory.clear(index)
            except Exception:
                self.logger.exception("Не вдалося прибрати зайве меню")

    def _clear_blocker(self, inventory, index: int) -> bool:
        """Звільняє слот: косметику прибирає, інші речі переносить у вільне місце."""
        item = self._slot_item(inventory, index)
        if _is_empty(item):
            return True
        text = _item_id(item).lower()
        if text.startswith("ilusium:") and "main_menu" not in text:
            try:
                inventory.set_item(index, None)
                return True
            except Exception:
                self.logger.exception("Не вдалося прибрати аксесуар зі слота меню")
                return False
        for slot in range(min(inventory.size, 36)):
            if slot == index:
                continue
            if _is_empty(self._slot_item(inventory, slot)):
                try:
                    inventory.set_item(slot, item)
                    inventory.set_item(index, None)
                    return True
                except Exception:
                    self.logger.exception("Не вдалося перенести річ зі слота меню")
                    return False
        return False

    def _sweep_drops(self, dimension, x: float, y: float, z: float) -> None:
        try:
            actors = list(dimension.actors)
        except Exception:
            return
        for actor in actors:
            try:
                if "item" not in str(actor.type):
                    continue
                loc = actor.location
                if abs(loc.x - x) > 8 or abs(loc.y - y) > 8 or abs(loc.z - z) > 8:
                    continue
                if self._is_menu(actor.item_stack):
                    actor.remove()
            except Exception:
                continue

    def on_command(self, sender: CommandSender, command: Command, args: list[str]) -> bool:
        if not isinstance(sender, Player):
            sender.send_message(T("ely.menu.only_players"))
            return True
        self.open_main(sender)
        return True

    # ---- forms ----

    def _text_page(self, player: Player, title, text) -> None:
        form = ActionForm(title=title, content=text)
        form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_main)
        player.send_form(form)

    def open_main(self, player: Player) -> None:
        menu = self.section("menu")
        # The menu resource pack (elysium_menu_ui) draws its own banner/grid menu when the title
        # carries the marker §m§e§n§u§r; without the pack it is just a plain form.
        title = str(menu.get("title", "§m§e§n§u§rELYZIUM"))
        form = ActionForm(title=title, content=T("ely.menu.greeting", player.name))

        def button(key: str, icon: str, on_click=None) -> None:
            text = T("ely.menu.btn." + key)
            if on_click is None:
                form.add_button(text, icon=icon)
            else:
                form.add_button(text, icon=icon, on_click=on_click)

        button("info", "textures/items/paper", self.open_info)
        button("history", "textures/items/book_writable", self.open_history)
        button("rules", "textures/items/book_enchanted", self.open_rules)
        button("ranks", "textures/ui/permissions_op_crown", self.open_ranks)
        button("accessories", "textures/items/leather_chestplate", self.open_accessories)
        button("economy", "textures/items/gold_ingot", self.open_economy)
        button("shops", "textures/items/emerald", self.open_shops)
        button("auction", "textures/items/gold_ingot", lambda p: p.perform_command("ah"))
        button("platforms", "textures/items/brick", lambda p: p.perform_command("platforms"))
        button("territory", "textures/items/map_filled", self.open_territory)
        button("arena", "textures/items/iron_sword", lambda p: p.perform_command("arena"))
        button("commands", "textures/items/book_normal", self.open_commands)
        button("promo", "textures/items/name_tag", self.open_promo)
        button("report", "textures/ui/elyzium/icon_report", lambda p: p.perform_command("report"))
        if player.has_permission("moderation.use"):
            button("moderation", "textures/ui/hammer_l", lambda p: p.perform_command("mod"))
            button("staff_help", "textures/items/book_writable", self.open_staff_help)
        # No "Close" button: the menu has its own close cross in the corner.
        player.send_form(form)

    def accessories_plugin(self):
        try:
            plugin = self.server.plugin_manager.get_plugin("accessories")
            return plugin if plugin is not None and plugin.is_enabled else None
        except Exception:
            return None

    def open_accessories(self, player: Player) -> None:
        plugin = self.accessories_plugin()
        if plugin is None:
            player.send_message(T("ely.menu.na.accessories"))
            return
        from endstone_accessories import ui as accessories_ui  # noqa: PLC0415

        accessories_ui.open_menu(plugin, player, on_back=self.open_main)

    def open_info(self, player: Player) -> None:
        self._text_page(player, T("ely.menu.info.title"), T("ely.menu.info.text"))

    def open_history(self, player: Player) -> None:
        self._text_page(player, T("ely.menu.history.title"), T("ely.menu.history.text"))

    def open_rules(self, player: Player) -> None:
        self._text_page(player, T("ely.menu.rules.title"), T("ely.menu.rules.text"))

    def open_commands(self, player: Player) -> None:
        self._text_page(player, T("ely.menu.commands.title"), T("ely.menu.commands.text"))

    def open_staff_help(self, player: Player) -> None:
        if not player.has_permission("moderation.use"):
            player.send_message(T("ely.menu.no_permission"))
            return
        admin_perms = (
            "ranks.admin",
            "promo.admin",
            "platforms.admin",
            "economy.admin",
            "territory.admin",
            "shops.admin",
            "mines.admin",
            "arena.admin",
        )
        key = "ely.menu.staff.text"
        if any(player.has_permission(p) for p in admin_perms):
            # Two lang texts cannot be glued into one form field, so the admin part opens as its own page.
            form = ActionForm(title=T("ely.menu.staff.title"), content=T(key))
            form.add_button(T("ely.menu.staff.title"), icon="textures/items/book_writable",
                            on_click=lambda p: self._text_page(p, T("ely.menu.staff.title"), T("ely.menu.staff.admin_text")))
            form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_main)
            player.send_form(form)
            return
        self._text_page(player, T("ely.menu.staff.title"), T(key))

    # ---- territory ----

    def territory_plugin(self):
        try:
            plugin = self.server.plugin_manager.get_plugin("territory")
            return plugin if plugin is not None and plugin.is_enabled else None
        except Exception:
            return None

    def open_territory(self, player: Player) -> None:
        plugin = self.territory_plugin()
        if plugin is None:
            player.send_message(T("ely.menu.na.territory"))
            return
        from endstone_territory import ui as territory_ui  # noqa: PLC0415

        territory_ui.open_menu(plugin, player, on_back=self.open_main)

    # ---- economy / shops ----

    def economy_plugin(self):
        try:
            plugin = self.server.plugin_manager.get_plugin("economy")
            return plugin if plugin is not None and plugin.is_enabled else None
        except Exception:
            return None

    def shops_plugin(self):
        try:
            plugin = self.server.plugin_manager.get_plugin("shops")
            return plugin if plugin is not None and plugin.is_enabled else None
        except Exception:
            return None

    def open_shops(self, player: Player) -> None:
        plugin = self.shops_plugin()
        if plugin is None:
            player.send_message(T("ely.menu.na.shops"))
            return
        from endstone_shops import ui as shops_ui  # noqa: PLC0415

        shops_ui.open_menu(plugin, player, on_back=self.open_main)

    def open_economy(self, player: Player) -> None:
        eco = self.economy_plugin()
        form = ActionForm(title=T("ely.menu.economy.title"), content=T("ely.menu.economy.intro"))
        if eco is None:
            form.content = T("ely.menu.na.economy")
        else:
            from endstone_economy import ui as eco_ui  # noqa: PLC0415

            balances = eco.balances(player)
            form.content = eco_ui._balance_lines(eco, balances, eco.lang_of(player))
            form.add_button(T("ely.menu.economy.btn.bank"), icon="textures/items/chest_minecart",
                            on_click=lambda p: eco_ui.open_bank(eco, p))
            form.add_button(T("ely.menu.economy.btn.exchange"), icon="textures/items/emerald",
                            on_click=lambda p: eco_ui.open_exchange(eco, p))
            form.add_button(T("ely.menu.economy.btn.pay"), icon="textures/ui/FriendsIcon",
                            on_click=lambda p: eco_ui.open_pay(eco, p))
            form.add_button(T("ely.menu.economy.btn.top"), icon="textures/items/gold_ingot",
                            on_click=lambda p: eco_ui.open_top(eco, p))
        form.add_button(T("ely.menu.economy.btn.help"), icon="textures/items/book_writable", on_click=self.open_economy_help)
        form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_main)
        player.send_form(form)

    def open_economy_help(self, player: Player) -> None:
        form = ActionForm(title=T("ely.menu.economy.help_title"), content=T("ely.menu.economy.help_text", f"{getattr(self.economy_plugin(), 'loss_percent', 10)}%"))
        form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_economy)
        player.send_form(form)

    # ---- ranks ----

    def _rank_price(self, rank_id: str) -> str | None:
        rank_cfg = dict(self.section("ranks").get(rank_id) or {})
        price = rank_cfg.get("price")
        if price is None:
            ranks = self.ranks_plugin()
            if ranks is not None:
                prices = dict((dict(ranks.config.get("donatello") or {})).get("monthly_prices") or {})
                price = prices.get(rank_id)
        if price is None:
            return None
        return f"{price:g}" if isinstance(price, (int, float)) else str(price)

    def open_ranks(self, player: Player) -> None:
        s = self.section("ranks")
        ranks = self.ranks_plugin()
        form = ActionForm(title=T("ely.menu.ranks.title"), content=T("ely.menu.ranks.intro"))
        if ranks is None:
            form.content = T("ely.menu.na.ranks")
        else:
            for group in ranks.storage.sorted_groups():
                price = self._rank_price(group.id)
                if not price and group.id not in s:
                    continue  # skip free/staff ranks that are not described in the config
                # The rank badge stays as the ranks plugin stores it; the price line is translated.
                badge = self._rank_badge(group, player)
                label = T("ely.menu.rank.button", badge, price) if price else badge
                icon = str(dict(s.get(group.id) or {}).get("icon") or RANK_ICONS.get(group.id, "textures/items/iron_sword"))
                form.add_button(label, icon=icon, on_click=lambda p, g=group: self.open_rank(p, g))
        if ranks is not None and getattr(ranks, "donatello", None) is not None:
            form.add_button(T("ely.menu.ranks.activate"), icon="textures/ui/confirm", on_click=ranks.open_activation)
        form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_main)
        player.send_form(form)

    @staticmethod
    def _rank_badge(group, player) -> str:
        """The rank badge in the reader's language (names for other languages: ely.ranks.group.<id>)."""
        try:
            from endstone_ranks.service import group_prefix  # noqa: PLC0415
            from endstone_ranks.i18n import lang_of  # noqa: PLC0415

            return f"{group_prefix(group, lang_of(player))}§r"
        except Exception:
            return f"{group.prefix or group.name}§r"

    def open_rank(self, player: Player, group) -> None:
        price = self._rank_price(group.id)
        badge = self._rank_badge(group, player)
        # One lang text per rank page: ely.menu.rank.<id>.page with the badge and price as parameters.
        if price:
            content = T(f"ely.menu.rank.{group.id}.page", badge, price)
        else:
            content = T(f"ely.menu.rank.{group.id}.page", badge, "-")
        form = ActionForm(title=badge, content=content)
        form.add_button(T("ely.menu.back"), icon=ICON_BACK, on_click=self.open_ranks)
        player.send_form(form)

    # ---- promo ----

    def open_promo(self, player: Player) -> None:
        def submit(p: Player, data: str) -> None:
            try:
                values = json.loads(data)
            except (TypeError, ValueError):
                return
            code = str(values[0] if values else "").strip()
            if not code:
                p.send_message(T("ely.menu.promo.empty"))
                return
            p.perform_command(f"promo {code}")

        form = ModalForm(
            title=T("ely.menu.promo.title"),
            controls=[TextInput(T("ely.menu.promo.label"), "CODE")],
            on_submit=submit,
        )
        player.send_form(form)


def _is_empty(item) -> bool:
    if item is None:
        return True
    try:
        if item.amount <= 0:
            return True
    except Exception:
        pass
    text = _item_id(item).lower()
    return text in ("", "minecraft:air", "air")


def _lock_in_inventory(item: ItemStack) -> None:
    """Не дає покласти предмет у скриню, бочку, ендер-скриню та інші контейнери."""
    try:
        nbt = item.nbt
        lock = CompoundTag()
        lock["mode"] = StringTag("lock_in_inventory")
        nbt["item_lock"] = lock
        item.nbt = nbt
    except Exception:
        return


def _item_id(item: ItemStack) -> str:
    kind = item.type
    raw = getattr(kind, "id", None)
    text = str(raw or kind)
    if ":" not in text:
        text = "minecraft:" + text
    return text
