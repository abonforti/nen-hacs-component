"""Tests for the diagnostics download."""

import json
import unittest
from unittest.mock import MagicMock

from custom_components.nen.const import CONF_EXCLUDED, DOMAIN
from custom_components.nen.coordinator import _parse_consumptions
from custom_components.nen.diagnostics import async_get_config_entry_diagnostics

SECRETS = (
    "home-secret",
    "sub-secret",
    "supply-secret",
    "pod-secret",
    "Via Segreta 1",
    "Casa segreta",
    "bill-secret",
    "user@example.com",
    "hunter2",
    "excluded-secret",
)

CONSUMPTIONS = {
    "annualConsumptions": {"totalConsumption": 12.11, "maxConsumption": 94},
    "consumptions": {
        "g2": {},
        "pastMonths": [
            {
                "period": "Oct, 2026",
                "realConsumption": "3.11",
                "estimatedConsumption": "0.00",
            }
        ],
    },
    "readings": [{"date": "2026-10-31T02:00:00.000Z", "data": [{"value": "949.00"}]}],
}


def make_entry() -> MagicMock:
    entry = MagicMock()
    entry.entry_id = "entry"
    entry.title = "user@example.com"
    entry.data = {"username": "user@example.com", "password": "hunter2"}
    entry.options = {CONF_EXCLUDED: ["excluded-secret"]}
    return entry


def make_hass(data) -> MagicMock:
    coordinator = MagicMock()
    coordinator.data = data
    coordinator.last_update_success = True
    hass = MagicMock()
    hass.data = {DOMAIN: {"entry": coordinator}}
    return hass


class DiagnosticsTest(unittest.IsolatedAsyncioTestCase):
    async def test_keeps_consumption_and_hides_identifiers(self):
        data = {
            "homes": {
                "home-secret": {
                    "id": "home-secret",
                    "name": "Casa segreta",
                    "address": "Via Segreta 1",
                    "is_default": True,
                }
            },
            "subscriptions": {
                "sub-secret": {
                    "id": "sub-secret",
                    "home_id": "home-secret",
                    "home_name": "Casa segreta",
                    "home_address": "Via Segreta 1",
                    "pod": "pod-secret",
                    "supply_id": "supply-secret",
                    "utility": "GA",
                    "last_bill": {"amount": 18.58, "number": "bill-secret"},
                    "consumptions": _parse_consumptions(CONSUMPTIONS),
                }
            },
            "legacy_subscription_ids": {"GA": "sub-secret"},
            "available": [{"id": "sub-secret", "pod": "pod-secret"}],
        }

        result = await async_get_config_entry_diagnostics(make_hass(data), make_entry())

        dumped = json.dumps(result)
        for secret in SECRETS:
            self.assertNotIn(secret, dumped)
        subscription = result["subscriptions"][0]
        self.assertEqual(subscription["utility"], "GA")
        self.assertEqual(subscription["last_bill"]["amount"], 18.58)
        self.assertEqual(
            subscription["consumptions"]["past_months"][0]["realConsumption"], "3.11"
        )
        self.assertEqual(
            subscription["consumptions"]["readings"][0]["data"][0]["value"], "949.00"
        )
        self.assertEqual(result["excluded_contracts"], 1)

    async def test_without_data(self):
        result = await async_get_config_entry_diagnostics(make_hass(None), make_entry())
        self.assertEqual(result["homes"], [])
        self.assertEqual(result["subscriptions"], [])


if __name__ == "__main__":
    unittest.main()
