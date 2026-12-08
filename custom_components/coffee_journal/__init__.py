"""Coffee Journal Integration for Home Assistant."""
import os
import json
import datetime
import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv
import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

DOMAIN = "coffee_journal"

SAVE_RECIPE_SCHEMA = vol.Schema({
    vol.Required("bean"): cv.string,
    vol.Required("method"): cv.string,
    vol.Required("grind"): cv.string,
    vol.Required("water"): vol.Coerce(float),
    vol.Required("beans"): vol.Coerce(float),
    vol.Optional("comment", default=""): cv.string,
})


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Настройка интеграции через YAML (опционально)."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Настройка интеграции через UI."""
    
    # Создаём папку для журнала
    journal_path = "/config/coffee_journal.md"
    if not os.path.exists(journal_path):
        with open(journal_path, "w", encoding="utf-8") as f:
            f.write("# Coffee Journal\n\n")
    
    # Создаём helper-ы
    await _create_helpers(hass)
    
    # Создаём дашборд
    await _create_dashboard(hass)
    
    # Регистрируем сервис
    async def save_recipe_service(call):
        """Сохранить рецепт кофе."""
        bean = call.data.get("bean", "Unknown")
        method = call.data.get("method", "Unknown")
        grind = call.data.get("grind", "Unknown")
        water = float(call.data.get("water", 0))
        beans = float(call.data.get("beans", 0))
        comment = call.data.get("comment", "")
        
        ratio = round(water / beans, 1) if beans > 0 else 0
        now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        
        log_entry = f"\n### {now} | {bean}\n**{method}** | Помол: {grind}\nЗерно: {beans}г → Вода: {water}г (Пропорция: 1:{ratio})\n💬 {comment}\n\n---\n"
        
        with open(journal_path, "a", encoding="utf-8") as f:
            f.write(log_entry)
        
        last_recipe = f"**{bean}** ({now})\n{method} | 1:{ratio} | {beans}г/{water}г"
        hass.states.async_set("input_text.coffee_last_recipe", last_recipe, {"icon": "mdi:coffee-maker"})
        
        await hass.services.async_call("input_text", "set_value", {"entity_id": "input_text.coffee_bean", "value": ""})
        await hass.services.async_call("input_text", "set_value", {"entity_id": "input_text.coffee_grind", "value": ""})
        await hass.services.async_call("input_number", "set_value", {"entity_id": "input_number.coffee_water", "value": 0})
        await hass.services.async_call("input_number", "set_value", {"entity_id": "input_number.coffee_beans", "value": 0})
        await hass.services.async_call("input_text", "set_value", {"entity_id": "input_text.coffee_comment", "value": ""})
        
        _LOGGER.info(f"Recipe saved: {bean} - {method}")
    
    hass.services.async_register(DOMAIN, "save_recipe", save_recipe_service, schema=SAVE_RECIPE_SCHEMA)
    
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Выгрузка интеграции."""
    hass.services.async_remove(DOMAIN, "save_recipe")
    return True


async def _create_helpers(hass: HomeAssistant):
    """Создать необходимые helper-ы."""
    from homeassistant.components.input_text import DOMAIN as INPUT_TEXT_DOMAIN
    from homeassistant.components.input_number import DOMAIN as INPUT_NUMBER_DOMAIN
    from homeassistant.components.input_select import DOMAIN as INPUT_SELECT_DOMAIN
    
    helpers_to_create = [
        {
            "domain": INPUT_TEXT_DOMAIN,
            "name": "coffee_bean",
            "config": {"name": "Coffee Bean", "min": 0, "max": 100, "pattern": None, "mode": "text", "icon": "mdi:bean"}
        },
        {
            "domain": INPUT_TEXT_DOMAIN,
            "name": "coffee_grind",
            "config": {"name": "Coffee Grind", "min": 0, "max": 50, "pattern": None, "mode": "text", "icon": "mdi:grain"}
        },
        {
            "domain": INPUT_TEXT_DOMAIN,
            "name": "coffee_comment",
            "config": {"name": "Coffee Comment", "min": 0, "max": 500, "pattern": None, "mode": "text", "icon": "mdi:comment-text-outline"}
        },
        {
            "domain": INPUT_TEXT_DOMAIN,
            "name": "coffee_last_recipe",
            "config": {"name": "Last Coffee Recipe", "min": 0, "max": 255, "pattern": None, "mode": "text", "icon": "mdi:coffee-maker"}
        },
        {
            "domain": INPUT_NUMBER_DOMAIN,
            "name": "coffee_water",
            "config": {"name": "Coffee Water (g)", "min": 0, "max": 1000, "step": 1, "mode": "box", "icon": "mdi:water"}
        },
        {
            "domain": INPUT_NUMBER_DOMAIN,
            "name": "coffee_beans",
            "config": {"name": "Coffee Beans (g)", "min": 0, "max": 100, "step": 0.1, "mode": "box", "icon": "mdi:weight-gram"}
        },
        {
            "domain": INPUT_SELECT_DOMAIN,
            "name": "coffee_method",
            "config": {
                "name": "Coffee Method",
                "options": ["V60", "Espresso", "AeroPress", "Turka", "French Press", "Chemex"],
                "icon": "mdi:coffee"
            }
        }
    ]
    
    for helper in helpers_to_create:
        entity_id = f"{helper['domain']}.{helper['name']}"
        if not hass.states.get(entity_id):
            try:
                await hass.services.async_call(
                    "homeassistant",
                    "reload_core_config",
                    {}
                )
                _LOGGER.info(f"Helper {entity_id} will be created on next reload")
            except Exception as e:
                _LOGGER.error(f"Failed to create {entity_id}: {e}")


async def _create_dashboard(hass: HomeAssistant):
    """Создать дашборд Coffee Journal через Store API."""
    from homeassistant.helpers.storage import Store
    # Полная конфигурация дашборда с карточками
    dashboard_config = {
        "mode": "storage",
        "icon": "mdi:coffee-maker",
        "title": "Coffee Journal",
        "show_in_sidebar": True,
        "require_admin": False,
        "filename": "lovelace_coffee_journal",
        "views": [
            {
                "title": "Coffee",
                "path": "coffee",
                "cards": [
                    {
                        "type": "heading",
                        "heading": "Coffee Preparation",
                        "icon": "mdi:coffee-maker",
                        "icon_color": "brown"
                    },
                    {
                        "type": "entities",
                        "entities": [
                            {"entity": "input_text.coffee_bean", "name": "Bean Name", "icon": "mdi:bean"},
                            {"entity": "input_select.coffee_method", "name": "Method", "icon": "mdi:coffee"},
                            {"entity": "input_text.coffee_grind", "name": "Grind", "icon": "mdi:grain"},
                            {"entity": "input_number.coffee_beans", "name": "Beans (g)", "icon": "mdi:weight-gram"},
                            {"entity": "input_number.coffee_water", "name": "Water (g)", "icon": "mdi:water"},
                            {"entity": "input_text.coffee_comment", "name": "Comment", "icon": "mdi:comment-text-outline"}
                        ]
                    },
                    {
                        "type": "button",
                        "name": "Save Recipe",
                        "icon": "mdi:content-save-check",
                        "tap_action": {
                            "action": "call-service",
                            "service": "coffee_journal.save_recipe",
                            "data": {
                                "bean": "{{ states('input_text.coffee_bean') }}",
                                "method": "{{ states('input_select.coffee_method') }}",
                                "grind": "{{ states('input_text.coffee_grind') }}",
                                "water": "{{ states('input_number.coffee_water') }}",
                                "beans": "{{ states('input_number.coffee_beans') }}",
                                "comment": "{{ states('input_text.coffee_comment') }}"
                            }
                        },
                        "color": "green"
                    },
                    {
                        "type": "markdown",
                        "title": "Last Recipe",
                        "content": "{{ states('input_text.coffee_last_recipe') }}"
                    },
                    {
                        "type": "markdown",
                        "title": "Full Journal",
                        "content": "{{ states('sensor.coffee_journal') }}"
                    }
                ]
            }
        ]
    }
    
    try:
        store = Store(hass, 1, "lovelace_dashboards")
        data = await store.async_load()
        
        if data is None:
            data = {"dashboards": {}}
        
        if "dashboards" not in data:
            data["dashboards"] = {}
        
        # Проверяем, существует ли уже дашборд
        if "coffee-journal" not in data["dashboards"]:
            data["dashboards"]["coffee-journal"] = dashboard_config
            await store.async_save(data)
            _LOGGER.info("Coffee Journal dashboard created successfully")
        else:
            _LOGGER.info("Coffee Journal dashboard already exists")
            
    except Exception as e:
        _LOGGER.error(f"Failed to create dashboard: {e}")
    
    # Сохраняем дашборд
    dashboard_path = "/config/.storage/lovelace_dashboards"
    try:
        if os.path.exists(dashboard_path):
            with open(dashboard_path, "r", encoding="utf-8") as f:
                dashboards = json.load(f)
        else:
            dashboards = {"version": 1, "minor_version": 1, "key": "lovelace_dashboards", "data": {"dashboards": {}}}
        
        dashboards["data"]["dashboards"]["coffee-journal"] = dashboard_config
        
        with open(dashboard_path, "w", encoding="utf-8") as f:
            json.dump(dashboards, f, indent=2)
        
        _LOGGER.info("Coffee Journal dashboard created")
    except Exception as e:
        _LOGGER.error(f"Failed to create dashboard: {e}")