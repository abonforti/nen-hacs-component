"""Monthly gas history, written to Home Assistant's long-term statistics.

NeN publishes gas one month at a time, about two months late, and may first
publish an estimate. A sensor can only record a value at the moment it arrives,
so the consumption of October would land in December. Statistics carry their own
date and can be written again, which puts every month in its place and lets a
real reading replace the estimate.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder.models import (
    StatisticData,
    StatisticMeanType,
    StatisticMetaData,
)
from homeassistant.components.recorder.statistics import (
    async_add_external_statistics,
    statistics_during_period,
)
from homeassistant.const import UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from homeassistant.util import slugify
from homeassistant.util.unit_conversion import VolumeConverter

from .const import DOMAIN
from .coordinator import _safe_float

# NeN writes the period as "Oct, 2026", always in English. strptime's %b follows
# the system locale, so the names are spelled out here.
_MONTHS = {
    name: number
    for number, name in enumerate(
        (
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ),
        start=1,
    )
}


def parse_months(past_months: list[dict]) -> list[tuple[datetime, float]]:
    """Return (start of the month, m³) for every usable month, oldest first."""
    months: dict[datetime, float] = {}
    for entry in past_months:
        name, _, year = str(entry.get("period") or "").partition(", ")
        if name not in _MONTHS or not year.isdecimal():
            continue
        real = _safe_float(entry.get("realConsumption"))
        estimated = _safe_float(entry.get("estimatedConsumption"))
        if real is None and estimated is None:
            continue
        start = datetime(
            int(year), _MONTHS[name], 1, tzinfo=dt_util.get_default_time_zone()
        )
        months[start] = (real or 0.0) + (estimated or 0.0)
    return sorted(months.items())


def gas_statistic_id(subscription: dict[str, Any]) -> str | None:
    """Return the statistic ID of a gas supply, or None when it has no PDR.

    The PDR identifies the meter, so the history carries on when a contract is
    renewed under a new subscription ID.
    """
    pod = slugify(subscription.get("pod") or "", separator="_")
    return f"{DOMAIN}:{pod}_gas_consumption" if pod else None


async def async_import_gas_history(
    hass: HomeAssistant, subscription: dict[str, Any]
) -> None:
    """Write every month NeN reports, replacing what was written before."""
    statistic_id = gas_statistic_id(subscription)
    consumptions = subscription.get("consumptions") or {}
    months = parse_months(consumptions.get("past_months") or [])
    if statistic_id is None or not months:
        return

    # Should NeN ever drop its oldest months, keep counting from the ones
    # already stored rather than from zero.
    total = await _sum_before(hass, statistic_id, months[0][0])
    statistics: list[StatisticData] = []
    for start, value in months:
        total += value
        statistics.append(
            StatisticData(start=start, state=round(value, 3), sum=round(total, 3))
        )

    async_add_external_statistics(
        hass,
        StatisticMetaData(
            mean_type=StatisticMeanType.NONE,
            has_sum=True,
            name=f"NeN Gas {subscription.get('home_name') or ''}".strip(),
            source=DOMAIN,
            statistic_id=statistic_id,
            unit_class=VolumeConverter.UNIT_CLASS,
            unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        ),
        statistics,
    )


async def _sum_before(hass: HomeAssistant, statistic_id: str, start: datetime) -> float:
    """Return the running total stored just before `start`, or zero."""
    stored = await get_instance(hass).async_add_executor_job(
        statistics_during_period,
        hass,
        dt_util.utc_from_timestamp(0),
        start,
        {statistic_id},
        "hour",
        None,
        {"sum"},
    )
    rows = stored.get(statistic_id)
    return float(rows[-1].get("sum") or 0.0) if rows else 0.0
