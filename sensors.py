"""Sensor for reading coffee journal."""
import os
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    """Set up coffee journal sensor."""
    async_add_entities([CoffeeJournalSensor()])

class CoffeeJournalSensor(SensorEntity):
    """Sensor that reads the coffee journal file."""
    
    def __init__(self):
        """Initialize the sensor."""
        self._attr_name = "Coffee Journal"
        self._attr_icon = "mdi:book-open-variant"
        self._attr_native_unit_of_measurement = None
        self._attr_state_class = None
    
    @property
    def native_value(self):
        """Return the state of the sensor."""
        journal_path = "/config/coffee_journal.md"
        if os.path.exists(journal_path):
            with open(journal_path, "r", encoding="utf-8") as f:
                return f.read()
        return "Journal is empty"
    
    async def async_update(self):
        """Update the sensor."""
        pass