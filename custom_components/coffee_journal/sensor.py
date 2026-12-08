"""Sensors for Coffee Journal integration."""
import os
import logging
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant, callback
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
    ])


class CoffeeJournalSensor(SensorEntity):
    """Сенсор с полным содержимым журнала."""

    _attr_name = "Coffee Journal"
    _attr_icon = "mdi:book-open-variant"
    _attr_entity_registry_enabled_default = True

    def __init__(self, hass: HomeAssistant):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_journal"
        self._journal_content = ""

    @property
    def native_value(self):
        return self._journal_content

    async def async_update(self):
        """Асинхронное чтение файла через executor."""
        try:
            content = await self._hass.async_add_executor_job(self._read_journal)
            self._journal_content = content
        except Exception as e:
            _LOGGER.error(f"Failed to read journal: {e}")

    def _read_journal(self) -> str:
        """Синхронное чтение (вызывается в executor)."""
        if os.path.exists(JOURNAL_PATH):
            with open(JOURNAL_PATH, "r", encoding="utf-8") as f:
                return f.read()
        return "Журнал пуст"


class CoffeeLastRecipeSensor(SensorEntity):
    """Сенсор с последним сохранённым рецептом."""

    _attr_name = "Coffee Last Recipe"
    _attr_icon = "mdi:coffee-maker"
    _attr_entity_registry_enabled_default = True

    def __init__(self, hass: HomeAssistant):
        self._hass = hass
        self._attr_unique_id = f"{DOMAIN}_last_recipe"
        self._last_recipe = "Ещё нет рецептов"

    @property
    def native_value(self):
        return self._last_recipe

    @callback
    def update_last_recipe(self, recipe: str):
        """Обновить последний рецепт (вызывается из сервиса)."""
        self._last_recipe = recipe
        self.async_write_ha_state()