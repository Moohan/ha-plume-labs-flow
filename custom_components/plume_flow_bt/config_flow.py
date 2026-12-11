"""Config flow for Plume Labs Flow 2."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.const import CONF_ADDRESS, CONF_NAME
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_HISTORY_INTERVAL,
    CONF_STREAMING,
    DEFAULT_HISTORY_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

class FlowBtConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Plume Labs Flow 2."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._discovery_info: BluetoothServiceInfoBleak | None = None
        self._discovered_devices: dict[str, str] = {}

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> FlowResult:
        """Handle bluetooth discovery."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()

        self._discovery_info = discovery_info
        return await self.async_step_user()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the user step to select a device."""
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()

            name = self._discovered_devices.get(address, address)
            return self.async_create_entry(
                title=name,
                data={CONF_ADDRESS: address, CONF_NAME: name},
                options={CONF_STREAMING: True, CONF_HISTORY_INTERVAL: DEFAULT_HISTORY_INTERVAL}
            )

        # Find devices
        for info in async_discovered_service_info(self.hass):
            if info.name and "FLOW" in info.name.upper():
                self._discovered_devices[info.address] = info.name

        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): vol.In(self._discovered_devices),
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry) -> FlowBtOptionsFlow:
        """Get the options flow for this handler."""
        return FlowBtOptionsFlow(config_entry)


class FlowBtOptionsFlow(config_entries.OptionsFlow):
    """Handle Flow BT options."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_STREAMING,
                        default=self.config_entry.options.get(CONF_STREAMING, True),
                    ): bool,
                    vol.Required(
                        CONF_HISTORY_INTERVAL,
                        default=self.config_entry.options.get(
                            CONF_HISTORY_INTERVAL, DEFAULT_HISTORY_INTERVAL
                        ),
                    ): vol.All(vol.Coerce(int), vol.Range(min=1)),
                }
            ),
        )
