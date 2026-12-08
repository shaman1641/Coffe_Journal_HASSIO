"""Sensors for Coffee Journal integration."""
import os
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)

DOMAIN = "coffee_journal"
DEFAULT_PATH = "/config/coffee_journal.md"
DEFAULT_METHODS = ["V60", "Espresso", "AeroPress", "Turka", "French Press", "Chemex"]


def _journal_path(hass) -> str:
    return hass.data.get(DOMAIN, {}).get("journal_path", DEFAULT_PATH)


def _methods(hass) -> list:
    return hass.data.get(DOMAIN, {}).get("methods", DEFAULT_METHODS)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
):
    async_add_entities([
        CoffeeJournalSensor(hass),
        CoffeeLastRecipeSensor(hass),
        CoffeeSettingsSensor(hass),
    ], update_before_add=True)


class CoffeeJournalSensor(SensorEntity):
    """Полный журнал — в attributes (state ограничен 255 символами)."""

    _attr_name = "Coffee Journal"
    _attr_icon = "mdi:book-open-variant"

    def __init__(self, hass):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_journal"
        self._content = ""

    @property
    def native_value(self):
        # Короткий state: количество рецептов (лимит 255 не нарушаем)
        return self._content.count("### ")

    @property
    def extra_state_attributes(self):
        return {"journal": self._content or "Журнал пуст"}

    async def async_update(self):
        self._content = await self._hass.async_add_executor_job(self._read)

    def _read(self) -> str:
        path = _journal_path(self._hass)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        return ""


class CoffeeLastRecipeSensor(SensorEntity):
    """Последний рецепт читается напрямую из hass.data — всегда свежий."""

    _attr_name = "Coffee Last Recipe"
    _attr_icon = "mdi:coffee-maker"

    def __init__(self, hass):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_last_recipe"

    @property
    def native_value(self):
        val = self._hass.data.get(DOMAIN, {}).get("last_recipe", "Ещё нет рецептов")
        # На всякий случай режем state до 255 (обычно и так короче)
        return val[:255] if val else "Ещё нет рецептов"


class CoffeeSettingsSensor(SensorEntity):
    """Сенсор настроек: путь в state, методы в attributes."""

    _attr_name = "Coffee Journal Settings"
    _attr_icon = "mdi:cog"

    def __init__(self, hass):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_settings"

    @property
    def native_value(self):
        return _journal_path(self._hass)

    @property
    def extra_state_attributes(self):
        return {"methods": _methods(self._hass)}