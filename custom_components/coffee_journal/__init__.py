"""Coffee Journal Integration for Home Assistant."""
import datetime
import logging
import os
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers import config_validation as cv
import voluptuous as vol
from .const import DOMAIN, PLATFORMS, DEFAULT_PATH, DEFAULT_METHODS
from .panel import async_register_panel, async_unregister_panel

_LOGGER = logging.getLogger(__name__)

SAVE_RECIPE_SCHEMA = vol.Schema({
    vol.Required("bean"): cv.string,
    vol.Required("method"): cv.string,
    vol.Required("grind"): cv.string,
    vol.Required("water"): vol.All(vol.Coerce(float), vol.Range(min=0, max=5000)),
    vol.Required("beans"): vol.All(vol.Coerce(float), vol.Range(min=0, max=1000)),
    vol.Optional("comment", default=""): cv.string,
})


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Настройка через YAML (не требуется)."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Настройка интеграции через UI."""
    # 1. Применяем опции ДО загрузки платформ, чтобы сенсоры их видели
    _apply_options(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    # 2. Создаём файл журнала по пути из настроек
    path = hass.data[DOMAIN]["journal_path"]
    await hass.async_add_executor_job(_ensure_journal_file, path)

    # 3. Загружаем платформы (сенсоры)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # 4. Регистрируем панель
    await async_register_panel(hass, config=hass.data[DOMAIN])

    # 5. Регистрируем сервис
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

        path = hass.data[DOMAIN]["journal_path"]
        await hass.async_add_executor_job(_append_to_journal, path, log_entry)

        # Сохраняем последний рецепт в hass.data (его читает сенсор)
        hass.data[DOMAIN]["last_recipe"] = (
            f"**{bean}** ({now})\n{method} | 1:{ratio} | {beans}г/{water}г"
        )

        # Обновляем сенсоры (blocking=True гарантирует свежесть к моменту ответа)
        await hass.services.async_call(
            "homeassistant", "update_entity",
            {"entity_id": ["sensor.coffee_journal", "sensor.coffee_last_recipe"]},
            blocking=True,
        )

        _LOGGER.info(f"Recipe saved: {bean} - {method}")

    hass.services.async_register(DOMAIN, "save_recipe", save_recipe_service,
                                 schema=SAVE_RECIPE_SCHEMA)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Выгрузка интеграции."""
    hass.services.async_remove(DOMAIN, "save_recipe")
    await async_unregister_panel(hass)
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data.pop(DOMAIN, None)
    return unload_ok


def _apply_options(hass: HomeAssistant, entry: ConfigEntry):
    """Применить опции интеграции."""
    opts = entry.options or {}
    methods_raw = opts.get("methods", DEFAULT_METHODS)
    if isinstance(methods_raw, str):
        methods = [m.strip() for m in methods_raw.splitlines() if m.strip()]
    else:
        methods = list(methods_raw)
    if not methods:
        methods = DEFAULT_METHODS.split("\n")

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN]["journal_path"] = opts.get("journal_path", DEFAULT_PATH)
    hass.data[DOMAIN]["methods"] = methods
    hass.data[DOMAIN].setdefault("last_recipe", "Ещё нет рецептов")


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry):
    """Реакция на изменение настроек."""
    try:
        _apply_options(hass, entry)
        # Создаём файл по новому пути, если его нет
        new_path = hass.data[DOMAIN]["journal_path"]
        await hass.async_add_executor_job(_ensure_journal_file, new_path)
        # Обновляем сенсоры
        ids = [
            e for e in ("sensor.coffee_journal", "sensor.coffee_journal_settings")
            if hass.states.get(e)
        ]
        if ids:
            await hass.services.async_call(
                "homeassistant", "update_entity", {"entity_id": ids}
            )
        _LOGGER.info("Coffee Journal options updated: %s", entry.options)
    except Exception:
        _LOGGER.exception("Coffee Journal options update failed (ignored)")


def _ensure_journal_file(path: str):
    """Создать файл журнала и родительскую папку, если их нет."""
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write("# Coffee Journal\n\n")

def _append_to_journal(path: str, text: str):
    """Дописать в журнал (создаёт папку и файл при необходимости)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)