"""Binary sensors for System Monitor Remote."""
from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo, EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import RemoteMonitorCoordinator


def _device(entry: ConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="DELROBCO",
        model="System Monitor",
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: RemoteMonitorCoordinator = hass.data[DOMAIN][entry.entry_id]
    coordinator.async_add_binary_sensors = async_add_entities
    if coordinator.data:
        coordinator._ensure_dynamic(coordinator.data)


class AcOnlineBinarySensor(CoordinatorEntity[RemoteMonitorCoordinator], BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = BinarySensorDeviceClass.PLUG

    def __init__(self, coordinator: RemoteMonitorCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_name = "AC online"
        self._attr_unique_id = f"{entry.unique_id}_ac_online"
        self._attr_suggested_object_id = "ac_online"
        self._attr_device_info = _device(entry)

    @property
    def is_on(self) -> bool | None:
        if self.coordinator.data is None:
            return None
        power = self.coordinator.data.get("power")
        if not isinstance(power, dict) or "ac_online" not in power:
            return None
        return bool(power["ac_online"])


def ac_online_sensors(
    coordinator: RemoteMonitorCoordinator,
    entry: ConfigEntry,
    power: dict[str, Any],
    known: set[str],
) -> list[AcOnlineBinarySensor]:
    if "ac_online" not in power:
        return []
    key = "power:ac_online"
    if key in known:
        return []
    known.add(key)
    return [AcOnlineBinarySensor(coordinator, entry)]
