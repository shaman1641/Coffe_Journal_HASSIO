"""Sensors for Coffee Journal integration."""
import os
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry

_LOGGER = logging.getLogger(__name__)

DOMAIN = "coffee_journal"
JOURNAL_PATH = "/config/coffee_journal.md"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
):
    """Set up coffee journal sensors."""
    async_add_entities([
        CoffeeJournalSensor(hass),
        CoffeeLastRecipeSensor(hass),
    ], update_before_add=True)


class CoffeeJournalSensor(SensorEntity):
    """Сенсор с полным содержимым журнала."""

    _attr_name = "Coffee Journal"
    _attr_icon = "mdi:book-open-variant"
    _attr_entity_registry_enabled_default = True

    def __init__(self, hass: HomeAssistant):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_journal"

    @property
    def native_value(self):
        if os.path.exists(JOURNAL_PATH):
            with open(JOURNAL_PATH, "r", encoding="utf-8") as f:
                return f.read()
        return "Журнал пуст"

    async def async_update(self):
        pass


class CoffeeLastRecipeSensor(SensorEntity):
    """Сенсор с последним сохранённым рецептом."""

    _attr_name = "Coffee Last Recipe"
    _attr_icon = "mdi:coffee-maker"
    _attr_entity_registry_enabled_default = True

    def __init__(self, hass: HomeAssistant):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_last_recipe"

    @property
    def native_value(self):
        return self._hass.data.get(DOMAIN, {}).get("last_recipe", "Ещё нет рецептов")

    async def async_update(self):
        pass