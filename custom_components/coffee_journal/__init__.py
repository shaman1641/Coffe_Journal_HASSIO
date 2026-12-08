"""Coffee Journal Integration for Home Assistant."""
import os
import datetime
import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv
import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

DOMAIN = "coffee_journal"
PLATFORMS = ["sensor"]
JOURNAL_PATH = "/config/coffee_journal.md"

SAVE_RECIPE_SCHEMA = vol.Schema({
    vol.Required("bean"): cv.string,
    vol.Required("method"): cv.string,
    vol.Required("grind"): cv.string,
    vol.Required("water"): vol.Coerce(float),
    vol.Required("beans"): vol.Coerce(float),
    vol.Optional("comment", default=""): cv.string,
})


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Настройка интеграции."""

    # Инициализируем хранилище данных интеграции
    hass.data.setdefault(DOMAIN, {"last_recipe": ""})

    # 1. Создаём файл журнала
    await hass.async_add_executor_job(_ensure_journal_file)

    # 2. Загружаем платформы (сенсоры!)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # 3. Создаём дашборд
    await _create_dashboard(hass)

    # 4. Регистрируем сервис
    async def save_recipe_service(call):
        bean = call.data.get("bean", "Unknown")
        method = call.data.get("method", "Unknown")
        grind = call.data.get("grind", "Unknown")
        water = float(call.data.get("water", 0))
        beans = float(call.data.get("beans", 0))
        comment = call.data.get("comment", "")

        ratio = round(water / beans, 1) if beans > 0 else 0
        now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

        log_entry = (
            f"\n### {now} | {bean}\n"
            f"**{method}** | Помол: {grind}\n"
            f"Зерно: {beans}г → Вода: {water}г (Пропорция: 1:{ratio})\n"
            f"💬 {comment}\n\n---\n"
        )

        await hass.async_add_executor_job(_append_to_journal, log_entry)

        # Сохраняем последний рецепт в hass.data (его читает сенсор)
        hass.data[DOMAIN]["last_recipe"] = (
            f"**{bean}** ({now})\n{method} | 1:{ratio} | {beans}г/{water}г"
        )

        # Обновляем оба сенсора
        await hass.services.async_call(
            "homeassistant", "update_entity",
            {"entity_id": ["sensor.coffee_journal", "sensor.coffee_last_recipe"]},
        )

        _LOGGER.info(f"Recipe saved: {bean} - {method}")

    hass.services.async_register(DOMAIN, "save_recipe", save_recipe_service,
                                 schema=SAVE_RECIPE_SCHEMA)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.services.async_remove(DOMAIN, "save_recipe")
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


def _ensure_journal_file():
    if not os.path.exists(JOURNAL_PATH):
        with open(JOURNAL_PATH, "w", encoding="utf-8") as f:
            f.write("# Coffee Journal\n\n")


def _append_to_journal(text: str):
    with open(JOURNAL_PATH, "a", encoding="utf-8") as f:
        f.write(text)


async def _create_dashboard(hass: HomeAssistant):
    """Создать дашборд с form card (без helper-ов)."""
    import asyncio
    from homeassistant.components.lovelace.const import DOMAIN as LOVELACE_DOMAIN
    from homeassistant.components.lovelace.dashboard import LovelaceDashboard
    from homeassistant.helpers.storage import Store

    panel_id = "coffee-journal"

    for _ in range(10):
        lovelace_data = hass.data.get(LOVELACE_DOMAIN)
        if lovelace_data and "dashboards" in lovelace_data:
            break
        await asyncio.sleep(1)
    else:
        _LOGGER.warning("Lovelace not ready; dashboard will appear after restart")
        return

    dashboards = lovelace_data["dashboards"]
    if panel_id in dashboards.dashboards:
        _LOGGER.info("Coffee Journal dashboard already exists")
        return

    dashboard_config = {
        "id": panel_id,
        "mode": "storage",
        "icon": "mdi:coffee-maker",
        "title": "Coffee Journal",
        "show_in_sidebar": True,
        "require_admin": False,
        "filename": f"lovelace_dashboard_{panel_id}",
    }

    # Дашборд с form card — ввод идёт напрямую в сервис, helper-ы не нужны
    views_config = {"views": [{
        "title": "Coffee",
        "path": "coffee",
        "cards": [
            {"type": "heading", "heading": "Приготовление кофе",
             "icon": "mdi:coffee-maker", "icon_color": "brown"},
            {
                "type": "form",
                "title": "Новый рецепт",
                "fields": [
                    {"type": "text", "name": "bean", "label": "Название зерна"},
                    {"type": "select", "name": "method", "label": "Способ приготовления",
                     "options": ["V60", "Espresso", "AeroPress", "Turka",
                                 "French Press", "Chemex"]},
                    {"type": "text", "name": "grind", "label": "Помол"},
                    {"type": "number", "name": "beans", "label": "Зерно (г)",
                     "min": 0, "max": 100, "step": 0.1},
                    {"type": "number", "name": "water", "label": "Вода (г)",
                     "min": 0, "max": 1000, "step": 1},
                    {"type": "textarea", "name": "comment", "label": "Комментарий"},
                ],
                "submit": {
                    "action": "call-service",
                    "service": "coffee_journal.save_recipe",
                    "data": {},
                },
            },
            {"type": "markdown", "title": "Последний рецепт",
             "content": "{{ states('sensor.coffee_last_recipe') }}"},
            {"type": "markdown", "title": "📖 Журнал рецептов",
             "content": "{{ states('sensor.coffee_journal') }}"},
        ],
    }]}

    try:
        dashboard = LovelaceDashboard(hass, panel_id, dashboard_config)
        dashboards.dashboards[panel_id] = dashboard

        views_store = Store(hass, 1, f"lovelace_dashboard_{panel_id}")
        await views_store.async_save(views_config)
        await dashboards.async_save()

        _LOGGER.info("Coffee Journal dashboard created successfully")
    except Exception as e:
        _LOGGER.error(f"Failed to create dashboard: {e}")
        dashboards.dashboards.pop(panel_id, None)