"""Home Assistant update MCP API integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.llm import async_get_apis, async_register_api

from .const import API_ID, DOMAIN
from .llm import HAUpdateAPI

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config) -> bool:
    """Set up the integration domain for config-entry setup."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Register this integration's dedicated LLM API on its config entry."""
    if not any(api.id == API_ID for api in async_get_apis(hass)):
        unregister = async_register_api(hass, HAUpdateAPI(hass))
        if callable(unregister):
            entry.async_on_unload(unregister)
        _LOGGER.info("Registered Home Assistant update LLM API '%s'", API_ID)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Config entry unload hooks unregister the API when supported by HA."""
    return True
