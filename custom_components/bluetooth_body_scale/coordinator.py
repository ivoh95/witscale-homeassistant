"""Coordinator for WiTscale S200/S220."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothScanningMode, BluetoothChange
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN, MANUFACTURER_ID, UNIT_MAP

_LOGGER = logging.getLogger(__name__)


def _get_bits_from_byte(b: int) -> list[int]:
    """Convert byte to list of 8 bits, index 7 is LSB."""
    arr = [0] * 8
    for i in range(7, -1, -1):
        arr[i] = b & 1
        b >>= 1
    return arr


def decode_scale_data(manufacturer_data: bytes) -> dict[str, Any] | None:
    if not manufacturer_data or len(manufacturer_data) < 9:
        return None
    
    try:
        # Calculate KEY: Company ID (0xCE, 0xF3) + first 4 payload bytes
        key = (0xCE + 0xF3) & 0xFF
        for i in range(4):
            key = (key + manufacturer_data[i]) & 0xFF
        
        # Decrypt data bytes 6, 7, 8
        d6 = (manufacturer_data[6] ^ key) & 0xFF  # unit/finish bits
        d7 = (manufacturer_data[7] ^ key) & 0xFF  # weight BCD
        d8 = (manufacturer_data[8] ^ key) & 0xFF  # weight BCD
        
        # Extract bits from decrypted d6
        s = _get_bits_from_byte(d6)
        
        # Finished bit: s[7] is LSB
        finished = bool(s[7])
        
        # Unit bits: s[6] and s[5]
        # (1,0) = LB, (0,0) = KG, (0,1) = ST
        unit_s6 = s[6]
        unit_s5 = s[5]
        
        if unit_s6 == 1 and unit_s5 == 0:
            unit_code = 1  # LB
        elif unit_s6 == 0 and unit_s5 == 0:
            unit_code = 0  # KG
        elif unit_s6 == 0 and unit_s5 == 1:
            unit_code = 2  # ST
        else:
            unit_code = -1
        
        # Parse weight from BCD-encoded bytes
        weight = None
        if len(manufacturer_data) >= 9:
            # BCD decoding
            weight = float(
                ((d7 >> 4) & 0x0F) * 100 +
                (d7 & 0x0F) * 10 +
                ((d8 >> 4) & 0x0F) * 1 +
                (d8 & 0x0F) * 0.1
            )
        
        return {
            "unit_code": unit_code,
            "unit": UNIT_MAP.get(unit_code),
            "finished": finished,
            "weight": weight,
        }
    
    except Exception as err:
        _LOGGER.debug("Error decoding scale data: %s", err)
        return None


class BodyScaleCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to handle Bluetooth Body Scale data."""
    
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
        )
        self.address = entry.data["address"]
        self._cancel_callback = None
        self._last_unit = None
        self._last_finished = None
    
    async def async_start(self) -> None:
        """Start listening for advertisements."""
        _LOGGER.debug("Starting Bluetooth listener for %s", self.address)
        
        self._cancel_callback = bluetooth.async_register_callback(
            self.hass,
            self._handle_bluetooth_event,
            {"address": self.address, "connectable": False},
            BluetoothScanningMode.PASSIVE,
        )
    
    async def async_stop(self) -> None:
        """Stop listening for advertisements."""
        if self._cancel_callback:
            self._cancel_callback()
            self._cancel_callback = None
    
    @callback
    def _handle_bluetooth_event(
        self,
        service_info: bluetooth.BluetoothServiceInfoBleak,
        change: BluetoothChange,
    ) -> None:
        """Handle a Bluetooth event."""
        if service_info.address != self.address:
            return
        
        # Extract manufacturer data
        manufacturer_data = service_info.manufacturer_data.get(MANUFACTURER_ID)
        if not manufacturer_data:
            return
        
        # Decode the data
        decoded = decode_scale_data(manufacturer_data)
        if not decoded:
            return
        
        # Track state changes
        self._last_unit = decoded["unit_code"]
        self._last_finished = decoded["finished"]
        
        # Always update data for realtime sensor
        # Add RSSI to the data
        decoded["rssi"] = service_info.rssi
        decoded["name"] = service_info.name or "WiTscale S200"
        
        # Update coordinator data
        self.async_set_updated_data(decoded)
