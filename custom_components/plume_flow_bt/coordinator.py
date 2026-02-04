"""Data coordinator for Plume Labs Flow 2."""
from __future__ import annotations

import logging
import asyncio
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .flow_bt_internal.client import Flow2Client
from .flow_bt_internal.protocol import decode_history_records
from .const import DOMAIN, CONF_STREAMING, CONF_HISTORY_INTERVAL

_LOGGER = logging.getLogger(__name__)

class FlowBtDataCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching Flow BT data."""

    def __init__(
        self,
        hass: HomeAssistant,
        address: str,
        entry: ConfigEntry,
    ) -> None:
        """Initialize."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            # If streaming is off, use the history interval for polling
            update_interval=None if entry.options.get(CONF_STREAMING, True)
            else timedelta(minutes=entry.options.get(CONF_HISTORY_INTERVAL, 60)),
        )
        self.address = address
        self.client = Flow2Client(address)
        self.entry = entry
        self._streaming_active = False

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from Flow 2."""
        if self.entry.options.get(CONF_STREAMING, True):
            if not self._streaming_active:
                await self.async_start_streaming()
            return self.data or {}

        # History mode: Connect, fetch, disconnect
        try:
            if not self.client.client or not self.client.client.is_connected:
                await self.client.connect()

            # Fetch history is async and results come via callback
            # For simplicity in this first version, we'll just read battery
            # and wait for any history packets if the client was already connected
            battery = await self.client.read_battery()
            return {"battery": battery, **(self.data or {})}
        except Exception as err:
            raise UpdateFailed(f"Error communicating with Flow 2: {err}") from err

    async def async_start_streaming(self) -> None:
        """Start streaming live data."""
        if self._streaming_active:
            return

        _LOGGER.info("Starting Flow 2 live stream for %s", self.address)
        try:
            await self.client.connect()
            await self.client.start_stream(self._on_data)
            self._streaming_active = True
        except Exception as err:
            _LOGGER.error("Failed to start Flow 2 stream: %s", err)

    def _on_data(self, msg_type: str, payload: Any) -> None:
        """Handle data from the client."""
        if msg_type == "live":
            self.async_set_updated_data(payload)
        elif msg_type == "history":
            records = decode_history_records(payload)
            if records:
                _LOGGER.info("Received %d history records from Flow 2", len(records))
                # In a full implementation, we would push these to HA long-term stats
                # or update the current state with the most recent record.
                self.async_set_updated_data({"pm25": records[0]["pm25"], "history_batch": len(records)})

    async def async_stop(self) -> None:
        """Stop the coordinator."""
        self._streaming_active = False
        await self.client.disconnect()
