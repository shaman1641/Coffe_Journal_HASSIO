"""Config flow for Coffee Journal integration."""
import logging
from homeassistant import config_entries
import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

DOMAIN = "coffee_journal"


class CoffeeJournalConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Coffee Journal."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            return self.async_create_entry(title="Coffee Journal", data={})

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
            description_placeholders={
                "info": "Интеграция автоматически создаст журнал, сенсоры и дашборд."
            },
        )

    @staticmethod
    def async_get_options_flow(config_entry):
        """Get the options flow for this handler."""
        return CoffeeJournalOptionsFlow()


class CoffeeJournalOptionsFlow(config_entries.OptionsFlow):
    """Handle Coffee Journal options.

    ВАЖНО: в HA 2026.12 config_entry — read-only property.
    НЕ делаем self.config_entry = config_entry!
    """

    async def async_step_init(self, user_input=None):
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({}),
            description_placeholders={
                "info": "Настройки Coffee Journal."
            },
        )