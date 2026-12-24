from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import CONF_EXCLUDED, DOMAIN
from .coordinator import NenDataCoordinator

# Anything that identifies the account, the property or the supply. The entry
# title is left out altogether because it is the account's email address.
TO_REDACT = {
    "id",
    "home_id",
    "home_name",
    "home_address",
    "name",
    "address",
    "pod",
    "supply_id",
    "number",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Return what NeN sent, without anything that identifies the account."""
    coordinator: NenDataCoordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data or {}

    return {
        "last_update_success": coordinator.last_update_success,
        "excluded_contracts": len(entry.options.get(CONF_EXCLUDED, [])),
        # Both mappings are keyed by NeN's own identifiers, which redacting
        # values would leave in place, so only the values are reported.
        "homes": async_redact_data(list(data.get("homes", {}).values()), TO_REDACT),
        "subscriptions": async_redact_data(
            list(data.get("subscriptions", {}).values()), TO_REDACT
        ),
    }
