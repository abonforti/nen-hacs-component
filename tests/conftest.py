"""Shared test setup."""

import enum

from homeassistant.components.recorder import models

# Home Assistant dropped Python 3.12 before it added StatisticMeanType, so pip
# resolves an older release there. Every release this integration supports has it.
if not hasattr(models, "StatisticMeanType"):
    models.StatisticMeanType = enum.IntEnum("StatisticMeanType", {"NONE": 0})
