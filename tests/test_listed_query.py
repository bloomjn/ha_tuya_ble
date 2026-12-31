"""Tests for requesting data points by id on firmware that ignores empty requests."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any
from unittest.mock import AsyncMock, PropertyMock, patch

from homeassistant.core import HomeAssistant
import pytest

from custom_components.tuya_ble import button
from custom_components.tuya_ble import coordinator as coordinator_module
from custom_components.tuya_ble.coordinator import TuyaBLECoordinator
from custom_components.tuya_ble.device_registry import get_mapped_dp_ids
from custom_components.tuya_ble.tuya_ble.const import TuyaBLECode
from tests.conftest import build_context, make_device

MAPPED = sorted(get_mapped_dp_ids("MPPT", "ma9qcjcn"))


@pytest.fixture(autouse=True)
def _no_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(coordinator_module, "LISTED_QUERY_SETTLE", 0)


def _solar(hass: HomeAssistant, answers: Any) -> tuple[Any, TuyaBLECoordinator, Any]:
    """Build a solar controller whose replies are decided by *answers*."""
    device, coordinator, product = build_context(hass)
    calls: list[list[int]] = []

    async def _request(dp_ids: Iterable[int]) -> bool:
        ids = list(dp_ids)
        calls.append(ids)
        coordinator._received_datapoints.update(answers(ids))
        return True

    device.update = AsyncMock(return_value=True)
    device.request_datapoints = _request
    return device, coordinator, (product, calls)


@pytest.fixture(name="solar_product", autouse=True)
def _solar_product() -> Any:
    with (
        patch.object(
            TuyaBLECoordinator, "queries_by_id", new_callable=PropertyMock
        ) as flag,
        patch.object(
            TuyaBLECoordinator,
            "_resolve_dp_classification",
            return_value=(True, frozenset(MAPPED)),
        ),
    ):
        flag.return_value = True
        yield flag


async def test_request_sends_ids_as_status_payload() -> None:
    """The list goes out as a status request, one byte per id."""
    device = make_device()
    with (
        patch.object(device, "_ensure_connected", new=AsyncMock()),
        patch.object(
            device, "_send_packet_while_connected", new=AsyncMock(return_value=True)
        ) as send,
    ):
        assert await device.request_datapoints([3, 105, 151]) is True
        assert await device.request_datapoints([]) is True
    send.assert_awaited_once_with(
        TuyaBLECode.FUN_SENDER_DEVICE_STATUS, bytes((3, 105, 151)), 0, True
    )


async def test_full_answer_needs_one_request(hass: HomeAssistant) -> None:
    """A device that answers the list is not asked again."""
    device, coordinator, (_, calls) = _solar(hass, lambda ids: ids)
    await coordinator._async_status_request()
    assert calls == [MAPPED]
    assert not device.sent


async def test_missing_points_are_requested_singly(hass: HomeAssistant) -> None:
    """Firmware that answers single ids only is still read completely."""
    _, coordinator, (_, calls) = _solar(hass, lambda ids: ids if len(ids) == 1 else [])
    await coordinator._async_status_request()
    assert calls == [MAPPED, *([dp_id] for dp_id in MAPPED)]


async def test_silent_device_is_not_asked_forever(hass: HomeAssistant) -> None:
    """A device that ignores every form is left alone after a few tries."""
    _, coordinator, (_, calls) = _solar(hass, lambda ids: [])
    await coordinator._async_status_request()
    assert len(calls) == 1 + coordinator_module.LISTED_QUERY_MAX_MISSES


async def test_refresh_button_requests_by_id(hass: HomeAssistant) -> None:
    """Refresh asks by id and writes nothing."""
    device, coordinator, (product, calls) = _solar(hass, lambda ids: ids)
    entity = button.TuyaBLERefreshStatusButton(hass, coordinator, device, product)
    await entity.async_press()
    assert calls == [MAPPED]
    assert not device.sent


async def test_other_products_are_unchanged(
    hass: HomeAssistant, solar_product: Any
) -> None:
    """Only listed products get the extra request."""
    solar_product.return_value = False
    device, coordinator, (_, calls) = _solar(hass, lambda ids: ids)
    await coordinator._async_status_request()
    device.update.assert_awaited_once_with()
    assert not calls


def test_solar_controller_is_listed() -> None:
    """The BJ2440N is the product this exists for, and stays read-only."""
    assert "ma9qcjcn" in coordinator_module.LISTED_QUERY_PRODUCTS
    assert len(MAPPED) == 26
