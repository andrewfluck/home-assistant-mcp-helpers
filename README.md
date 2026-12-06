# Home Assistant MCP Helpers

An extensible collection of admin-only MCP helper tools for Home Assistant, exposed through its built-in Model Context Protocol Server. The first helper set lists and installs Home Assistant update entities; new helpers can be added as the project grows.

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ha_update_mcp)

## Install

Install through HACS (once published), or manually copy `custom_components/ha_update_mcp/` into the `custom_components/` directory of your Home Assistant configuration, then restart Home Assistant and add **Home Assistant MCP Helpers** under Settings → Devices & services → Add integration.

When the integration is set up, configure Home Assistant's built-in MCP Server to expose the **Home Assistant MCP Helpers** API. Its endpoint is `https://<HA host>/api/mcp/ha_helpers`; use an administrator-authenticated MCP client.

## Included helper tools

- `ha_update_mcp__list_available_updates` — read-only inventory of available update entities.
- `ha_update_mcp__install_available_update` — install a specific update after explicit authorization. It creates a backup by default; pass `backup: false` only when the update does not support backups.

Updates can restart or disrupt Home Assistant, integrations, or devices. Review the exact target and authorize each update before installing. Within each HA instance, install updates sequentially and wait for each to finish; separate instances may be updated in parallel.

## Contributing

Add new helper modules under `custom_components/ha_update_mcp/`, then register their API/tools in the integration. Keep each helper narrowly scoped, document side effects, and require explicit authorization for destructive actions.
