"""Coffee Journal Integration for Home Assistant."""
import datetime, logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv
import voluptuous as vol
from .const import DOMAIN, PLATFORMS, JOURNAL_PATH
from .panel import async_register_panel, async_unregister_panel
import os

_LOGGER = logging.getLogger(__name__)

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
    hass.data.setdefault(DOMAIN, {"last_recipe": ""})
    await hass.async_add_executor_job(_ensure_journal_file)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await async_register_panel(hass)

    async def save_recipe_service(call):
        bean = call.data.get("bean", "Unknown")
        method = call.data.get("method", "Unknown")
        grind = call.data.get("grind", "Unknown")
        water = float(call.data.get("water", 0))
        beans = float(call.data.get("beans", 0))
        comment = call.data.get("comment", "")
        ratio = round(water / beans, 1) if beans > 0 else 0
        now = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
        log_entry = (f"\n### {now} | {bean}\n**{method}** | Помол: {grind}\n"
                     f"Зерно: {beans}г → Вода: {water}г (Пропорция: 1:{ratio})\n💬 {comment}\n\n---\n")
        await hass.async_add_executor_job(_append_to_journal, log_entry)
        hass.data[DOMAIN]["last_recipe"] = f"**{bean}** ({now})\n{method} | 1:{ratio} | {beans}г/{water}г"
        await hass.services.async_call("homeassistant", "update_entity",
            {"entity_id": ["sensor.coffee_journal", "sensor.coffee_last_recipe"]})
        _LOGGER.info(f"Recipe saved: {bean} - {method}")

    hass.services.async_register(DOMAIN, "save_recipe", save_recipe_service, schema=SAVE_RECIPE_SCHEMA)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.services.async_remove(DOMAIN, "save_recipe")
    await async_unregister_panel(hass)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

def _ensure_journal_file():
    if not os.path.exists(JOURNAL_PATH):
        with open(JOURNAL_PATH, "w", encoding="utf-8") as f:
            f.write("# Coffee Journal\n\n")

def _append_to_journal(text: str):
    with open(JOURNAL_PATH, "a", encoding="utf-8") as f:
        f.write(text)