"""Sidebar panel registration for Coffee Journal."""
from __future__ import annotations

import hashlib
import inspect
import logging
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PANEL_ICON, PANEL_NAME, PANEL_URL

_LOGGER = logging.getLogger(__name__)
_STATIC_URL_KEY = f"{DOMAIN}_panel_static_url"


def _accepts_handle_safe_area() -> bool:
    """HA 2026.8+: panel_custom.async_register_panel(handle_safe_area=...)."""
    try:
        params = inspect.signature(panel_custom.async_register_panel).parameters
    except (TypeError, ValueError):
        return False
    return "handle_safe_area" in params


async def _file_hash(hass: HomeAssistant, path: Path) -> str:
    """Короткий хэш файла для cache busting."""
    try:
        content = await hass.async_add_executor_job(path.read_bytes)
        return hashlib.sha256(content).hexdigest()[:8]
    except OSError:
        return "0"


async def async_register_panel(
    hass: HomeAssistant, *, force: bool = False, config: dict | None = None
) -> None:
    """Регистрация панели Coffee Journal."""
    if hass.data.get(DOMAIN, {}).get("_panel_registered") and not force:
        return

    panel_path = Path(__file__).parent / "frontend" / "coffee-panel.js"
    version = await _file_hash(hass, panel_path)
    versioned_url = f"{PANEL_URL}_{version}"

    # Статический путь регистрируется один раз на версию
    if hass.data.get(_STATIC_URL_KEY) != versioned_url:
        await hass.http.async_register_static_paths([
            StaticPathConfig(versioned_url, str(panel_path), False)
        ])
        hass.data[_STATIC_URL_KEY] = versioned_url

    # Удаляем старую регистрацию, если есть
    if PANEL_NAME in hass.data.get(frontend.DATA_PANELS, {}):
        frontend.async_remove_panel(hass, PANEL_NAME, warn_if_unknown=False)

    extra = {"handle_safe_area": True} if _accepts_handle_safe_area() else {}
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_NAME,
        webcomponent_name="coffee-journal-panel",
        sidebar_title="Coffee Journal",
        sidebar_icon=PANEL_ICON,
        module_url=versioned_url,
        require_admin=False,
        config=config or {},
        **extra,
    )

    hass.data.setdefault(DOMAIN, {})["_panel_registered"] = True
    _LOGGER.debug("Coffee Journal panel registered (v=%s)", version)


async def async_unregister_panel(hass: HomeAssistant) -> None:
    """Удаление панели."""
    if not hass.data.get(DOMAIN, {}).get("_panel_registered"):
        return
    frontend.async_remove_panel(hass, PANEL_NAME, warn_if_unknown=False)
    hass.data.setdefault(DOMAIN, {})["_panel_registered"] = False
    _LOGGER.debug("Coffee Journal panel removed")