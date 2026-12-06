"""Home Assistant LLM API exposing update inventory and install tools."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm

from .const import API_ID, API_NAME, DOMAIN


class ListAvailableUpdates(llm.Tool):
    """Return update entities currently available to install."""

    name = f"{DOMAIN}__list_available_updates"
    title = "List available Home Assistant updates"
    description = (
        "List update entities whose state is on, with installed and latest versions, "
        "release summary, and release URL. Read-only."
    )
    integration = DOMAIN
    parameters = vol.Schema({})
    annotations = llm.ToolAnnotations(
        read_only=True, destructive=False, idempotent=True, open_world=False
    )

    async def async_call(self, hass, tool_input, llm_context):
        """Return current available update metadata."""
        updates = []
        for state in hass.states.async_all("update"):
            if state.state != "on":
                continue
            attrs = state.attributes
            updates.append(
                {
                    "entity_id": state.entity_id,
                    "title": attrs.get("title") or state.name or state.entity_id,
                    "installed_version": attrs.get("installed_version"),
                    "latest_version": attrs.get("latest_version"),
                    "release_summary": attrs.get("release_summary"),
                    "release_url": attrs.get("release_url"),
                }
            )
        return llm.ToolResult(data={"updates": updates, "count": len(updates)})


class InstallAvailableUpdate(llm.Tool):
    """Install one exact available update after explicit user authorization."""

    name = f"{DOMAIN}__install_available_update"
    title = "Install one Home Assistant update"
    description = (
        "Install one currently available update by exact entity_id. Only call after the "
        "user explicitly authorizes installing this specific update. Creates a backup by default "
        "when supported; if the target does not support backups, retry with backup=false."
    )
    integration = DOMAIN
    parameters = vol.Schema(
        {
            vol.Required("entity_id", description="Exact update entity ID"): str,
            vol.Optional(
                "backup",
                default=True,
                description="Create a backup first; use false when this update does not support backups",
            ): bool,
        }
    )
    annotations = llm.ToolAnnotations(
        read_only=False, destructive=True, idempotent=False, open_world=False
    )

    async def async_call(self, hass, tool_input, llm_context):
        """Validate target then invoke HA's update.install action."""
        entity_id = tool_input.tool_args["entity_id"]
        if not entity_id.startswith("update."):
            raise HomeAssistantError("entity_id must identify an update entity")
        state = hass.states.get(entity_id)
        if state is None or state.domain != "update" or state.state != "on":
            raise HomeAssistantError(f"Update is not currently available: {entity_id}")
        await hass.services.async_call(
            "update",
            "install",
            {"entity_id": entity_id, "backup": tool_input.tool_args.get("backup", True)},
            blocking=True,
            context=llm_context.context,
        )
        return llm.ToolResult(data={"success": True, "entity_id": entity_id})


class HAUpdateAPI(llm.API):
    """Dedicated LLM API served by Home Assistant's MCP integration."""

    def __init__(self, hass: HomeAssistant) -> None:
        super().__init__(hass=hass, id=API_ID, name=API_NAME, requires_admin=True)

    async def async_get_api_instance(self, llm_context: llm.LLMContext) -> llm.APIInstance:
        """Return tools for an authenticated administrator request."""
        return llm.APIInstance(
            api=self,
            api_prompt=(
                f"Use {DOMAIN}__list_available_updates to list available updates. "
                f"Only call {DOMAIN}__install_available_update when the user explicitly authorizes "
                "installing that specific update. Installation creates a backup by default. "
                "If the update reports that backups are unsupported, retry that same update "
                "with backup=false; never omit the update solely for that reason."
            ),
            llm_context=llm_context,
            tools=[ListAvailableUpdates(), InstallAvailableUpdate()],
        )
