"""Config flow for Coffee Journal integration."""
import logging
from homeassistant import config_entries
from homeassistant.helpers import selector
import voluptuous as vol

from .const import DOMAIN, DEFAULT_PATH, DEFAULT_METHODS

_LOGGER = logging.getLogger(__name__)


class CoffeeJournalConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(
                title="Coffee Journal",
                data={},
                options={"journal_path": DEFAULT_PATH, "methods": DEFAULT_METHODS},
            )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
            description_placeholders={
                "info": "Интеграция создаст журнал, сенсоры и панель. "
                        "Настроить путь и список способов можно после установки."
            },
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        """HA вызывает это через класс — обязателен @staticmethod."""
        return CoffeeJournalOptionsFlow()


class CoffeeJournalOptionsFlow(config_entries.OptionsFlow):
    """Настройки: путь к журналу и список способов приготовления."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        cur = self.config_entry.options or {}

        schema = vol.Schema({
            vol.Required(
                "journal_path",
                default=cur.get("journal_path", DEFAULT_PATH),
            ): selector.TextSelector(
                selector.TextSelectorConfig(
                    type=selector.TextSelectorType.TEXT,
                    multiline=False,
                )
            ),
            vol.Required(
                "methods",
                default=cur.get("methods", DEFAULT_METHODS),
            ): selector.TextSelector(
                selector.TextSelectorConfig(
                    type=selector.TextSelectorType.TEXT,
                    multiline=True,
                )
            ),
        })

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            description_placeholders={
                "hint_methods": "Один способ приготовления на строку.",
                "hint_path": "Абсолютный путь к файлу журнала Markdown.",
            },
        )