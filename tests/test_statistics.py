"""Tests for the monthly gas history."""

import unittest
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock, patch
from zoneinfo import ZoneInfo

from custom_components.nen.statistics import (
    async_import_gas_history,
    gas_statistic_id,
    parse_months,
)

ROME = ZoneInfo("Europe/Rome")
MODULE = "custom_components.nen.statistics"


def month(period, real="0.00", estimated="0.00") -> dict:
    return {
        "period": period,
        "realConsumption": real,
        "estimatedConsumption": estimated,
    }


def gas(*months, pod="01234567890123") -> dict:
    return {
        "utility": "GA",
        "pod": pod,
        "home_name": "Casa",
        "consumptions": {"past_months": list(months)},
    }


class RomeTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        patcher = patch(f"{MODULE}.dt_util.get_default_time_zone", return_value=ROME)
        patcher.start()
        self.addCleanup(patcher.stop)


class ParseMonthsTest(RomeTestCase):
    def test_a_month_starts_at_local_midnight(self):
        ((start, value),) = parse_months([month("Oct, 2026", "3.11")])
        self.assertEqual(start, datetime(2026, 10, 1, tzinfo=ROME))
        self.assertEqual(start.astimezone(UTC), datetime(2026, 9, 30, 22, tzinfo=UTC))
        self.assertEqual(value, 3.11)

    def test_months_are_sorted(self):
        parsed = parse_months([month("Jan, 2026", "2"), month("Dec, 2025", "1")])
        self.assertEqual([value for _, value in parsed], [1.0, 2.0])

    def test_an_estimate_counts_until_the_reading_arrives(self):
        ((_, value),) = parse_months([month("Nov, 2026", estimated="9.00")])
        self.assertEqual(value, 9.0)

    def test_a_month_without_consumption_is_kept(self):
        ((_, value),) = parse_months([month("Aug, 2026")])
        self.assertEqual(value, 0.0)

    def test_unusable_entries_are_skipped(self):
        parsed = parse_months(
            [
                {},
                month("2026-10", "1"),
                month("Ott, 2026", "1"),
                month("Oct, ", "1"),
                month("Oct, 2026", None, None),
            ]
        )
        self.assertEqual(parsed, [])


class StatisticIdTest(unittest.TestCase):
    def test_it_follows_the_meter(self):
        self.assertEqual(gas_statistic_id(gas()), "nen:01234567890123_gas_consumption")

    def test_no_pdr_means_no_history(self):
        self.assertIsNone(gas_statistic_id(gas(pod=None)))


class ImportTest(RomeTestCase):
    async def _import(self, subscription, stored=None):
        recorder = MagicMock()
        recorder.async_add_executor_job = AsyncMock(return_value=stored or {})
        with (
            patch(f"{MODULE}.get_instance", return_value=recorder),
            patch(f"{MODULE}.async_add_external_statistics") as add,
        ):
            await async_import_gas_history(MagicMock(), subscription)
        return add

    async def test_months_accumulate(self):
        add = await self._import(
            gas(month("Sep, 2026", "2.91"), month("Oct, 2026", "3.11"))
        )
        _, metadata, rows = add.call_args.args
        self.assertEqual(metadata["statistic_id"], "nen:01234567890123_gas_consumption")
        self.assertEqual(metadata["unit_of_measurement"], "m³")
        self.assertTrue(metadata["has_sum"])
        self.assertEqual([row["state"] for row in rows], [2.91, 3.11])
        self.assertEqual([row["sum"] for row in rows], [2.91, 6.02])

    async def test_counting_resumes_from_months_nen_no_longer_reports(self):
        add = await self._import(
            gas(month("Oct, 2026", "3")),
            stored={"nen:01234567890123_gas_consumption": [{"sum": 5.0}, {"sum": 9.0}]},
        )
        self.assertEqual([row["sum"] for row in add.call_args.args[2]], [12.0])

    async def test_nothing_is_written_without_usable_data(self):
        for subscription in (
            gas(),
            gas(month("Oct, 2026", "3"), pod=None),
            {"utility": "GA", "pod": "01234567890123", "consumptions": None},
        ):
            with self.subTest(subscription=subscription):
                (await self._import(subscription)).assert_not_called()


if __name__ == "__main__":
    unittest.main()
