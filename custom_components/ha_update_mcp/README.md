# Home Assistant MCP Helpers

A collection of Home Assistant MCP helper tools, implemented as one admin-only Home Assistant LLM API exposed through the built-in MCP Server. Add future helper tool modules under `custom_components/ha_update_mcp/` and register them with the API.

The first helper set covers update inventory and installation. Home Assistant exposes the API at:

`https://<HA host>/api/mcp/ha_helpers`

Tools:

- `ha_update_mcp__list_available_updates`: read-only list of `update.*` entities whose state is `on`.
- `ha_update_mcp__install_available_update`: installs one exact available update; creates a backup by default. If the update reports backups are unsupported, retry with `backup: false`.

## Install

Install separately on each HA instance. Before changing config, make a backup.

1. Copy the entire `custom_components/ha_update_mcp/` folder into `<HA config>/custom_components/ha_update_mcp/` (the HA config directory is the folder containing `configuration.yaml`). Create `custom_components` if it does not exist.
2. **Do not add `ha_update_mcp:` to configuration.yaml.** This integration is config-entry based, not YAML configured.
3. Restart Home Assistant.
4. In Settings → Devices & services → Add integration, search for **Home Assistant MCP Helpers** and add it.
5. If the built-in Model Context Protocol Server integration was already configured before this API was registered, remove and re-add that MCP Server config entry so it refreshes its API list; select **Home Assistant MCP Helpers** if prompted. This is the behavior documented by the ESPHome integration pattern.
6. Use the dedicated endpoint `https://<HA host>/api/mcp/ha_helpers` with an administrator-authenticated MCP client. API ID: `ha_helpers`.

## Safety

Listing is read-only. Installation requires one exact available `update.*` entity in state `on`, then calls Home Assistant's `update.install` with `backup: true` by default. If that update does not support backups, retry with `backup: false`. Installing can restart or disrupt the updated component/device. Only invoke the install tool after explicit authorization for that specific update.

## Compatibility

This follows Home Assistant's documented `llm.API` / `async_register_api` config-entry pattern used by custom integrations. It was only syntax-checked, not run inside HA; validate it against your exact HA release before installing. APIs may change between releases.
