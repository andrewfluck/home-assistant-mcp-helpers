"""Config flow for the Home Assistant MCP Helpers integration."""
from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import API_NAME, DOMAIN


class HAUpdateMCPConfigFlow(ConfigFlow, domain=DOMAIN):
    """Single-instance confirmation flow; no credentials or options required."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm setup and create the config entry."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            return self.async_create_entry(title=API_NAME, data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
