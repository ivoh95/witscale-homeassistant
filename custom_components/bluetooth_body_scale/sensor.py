"""Sensor platform for WiTscale S200/S220."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    UnitOfMass,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, UNIT_KG, UNIT_LB, UNIT_ST
from .coordinator import BodyScaleCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    coordinator: BodyScaleCoordinator = hass.data[DOMAIN][entry.entry_id]
    
    async_add_entities(
        [
            BodyScaleWeightSensor(coordinator, entry),
            BodyScaleRealtimeWeightSensor(coordinator, entry),
            BodyScaleUnitSensor(coordinator, entry),
            BodyScaleRSSISensor(coordinator, entry),
        ]
    )


class BodyScaleEntity(CoordinatorEntity[BodyScaleCoordinator]):
    """Base entity for WiTscale S200/S220 sensors."""
    
    def __init__(self, coordinator: BodyScaleCoordinator, entry: ConfigEntry) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.data["address"])},
            name=coordinator.data.get("name", "WiTscale S200") if coordinator.data else "WiTscale S200",
            manufacturer="WiTscale",
            model="S200/S220",
        )


class BodyScaleWeightSensor(BodyScaleEntity, SensorEntity):
    """Weight sensor for Body Scale - shows last stable reading."""
    
    _attr_device_class = SensorDeviceClass.WEIGHT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfMass.KILOGRAMS
    _attr_suggested_display_precision = 1
    
    def __init__(self, coordinator: BodyScaleCoordinator, entry: ConfigEntry) -> None:
        """Initialize the weight sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.data['address']}_weight"
        self._attr_name = "Weight"
        self._last_stable_weight = None
    
    @property
    def native_value(self) -> float | None:
        """Return the last stable weight value (when finished=True)."""
        if not self.coordinator.data:
            return self._last_stable_weight
        
        # Only update when finished flag is set
        if not self.coordinator.data.get("finished"):
            return self._last_stable_weight
        
        weight = self.coordinator.data.get("weight")
        unit = self.coordinator.data.get("unit")
        
        if weight is None:
            return self._last_stable_weight
        
        # Weight is transmitted in the scale's configured unit
        # Always convert to kg for HA's native unit
        if unit == UNIT_LB:
            converted = round(weight * 0.453592, 1)
        elif unit == UNIT_ST:
            # Stone format: e.g., 121.3 means 12 stone 13 pounds
            stones = int(weight // 10)
            pounds = int(weight % 10)
            total_pounds = stones * 14 + pounds  # 1 stone = 14 pounds
            converted = round(total_pounds * 0.453592, 1)
        elif unit == UNIT_KG:
            converted = round(weight, 1)
        else:
            converted = round(weight, 1)
        
        self._last_stable_weight = converted
        return converted
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if not self.coordinator.data:
            return {}
        
        return {
            "unit": self.coordinator.data.get("unit"),
            "finished": self.coordinator.data.get("finished"),
            "raw_weight": self.coordinator.data.get("weight"),
        }


class BodyScaleRealtimeWeightSensor(BodyScaleEntity, SensorEntity):
    """Realtime weight sensor for Body Scale - updates continuously."""
    
    _attr_device_class = SensorDeviceClass.WEIGHT
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfMass.KILOGRAMS
    _attr_suggested_display_precision = 1
    _attr_entity_registry_enabled_default = False
    
    def __init__(self, coordinator: BodyScaleCoordinator, entry: ConfigEntry) -> None:
        """Initialize the realtime weight sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.data['address']}_weight_realtime"
        self._attr_name = "Weight Realtime"
    
    @property
    def native_value(self) -> float | None:
        """Return the current weight value (updates continuously)."""
        if not self.coordinator.data:
            return None
        
        weight = self.coordinator.data.get("weight")
        unit = self.coordinator.data.get("unit")
        
        if weight is None:
            return None
        
        # Weight is transmitted in the scale's configured unit
        # Always convert to kg for HA's native unit
        if unit == UNIT_LB:
            return round(weight * 0.453592, 1)
        elif unit == UNIT_ST:
            # Stone format: e.g., 121.3 means 12 stone 13 pounds
            stones = int(weight // 10)
            pounds = int(weight % 10)
            total_pounds = stones * 14 + pounds  # 1 stone = 14 pounds
            return round(total_pounds * 0.453592, 1)
        elif unit == UNIT_KG:
            return round(weight, 1)
        
        # Default: assume kg if unit unknown
        return round(weight, 1)
    
    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if not self.coordinator.data:
            return {}
        
        return {
            "unit": self.coordinator.data.get("unit"),
            "finished": self.coordinator.data.get("finished"),
            "raw_weight": self.coordinator.data.get("weight"),
        }


class BodyScaleUnitSensor(BodyScaleEntity, SensorEntity):
    """Unit sensor for Body Scale."""
    
    _attr_icon = "mdi:weight-kilogram"
    
    def __init__(self, coordinator: BodyScaleCoordinator, entry: ConfigEntry) -> None:
        """Initialize the unit sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.data['address']}_unit"
        self._attr_name = "Unit"
    
    @property
    def native_value(self) -> str | None:
        """Return the unit value."""
        if not self.coordinator.data:
            return None
        
        return self.coordinator.data.get("unit")


class BodyScaleRSSISensor(BodyScaleEntity, SensorEntity):
    """RSSI sensor for Body Scale."""
    
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = SIGNAL_STRENGTH_DECIBELS_MILLIWATT
    _attr_entity_registry_enabled_default = False
    
    def __init__(self, coordinator: BodyScaleCoordinator, entry: ConfigEntry) -> None:
        """Initialize the RSSI sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.data['address']}_rssi"
        self._attr_name = "Signal Strength"
    
    @property
    def native_value(self) -> int | None:
        """Return the RSSI value."""
        if not self.coordinator.data:
            return None
        
        return self.coordinator.data.get("rssi")
