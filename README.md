# NeN Energy for Home Assistant

![HACS](https://img.shields.io/badge/HACS-Custom-41BDF5?logo=homeassistant)
![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.4.4%2B-41BDF5?logo=homeassistant)
![License](https://img.shields.io/badge/License-MIT-green)

Integrates the Italian energy provider NeN (nen.it) into Home Assistant via their unofficial API.

## What It Does

This integration polls NeN's API every 6 hours and exposes sensors for electricity and gas account monitoring, including year-to-date consumption, daily/monthly readings, subscription fees, and commodity unit prices. Data is pulled directly from your active NeN account.

## Sensors

| Sensor | Description | Unit |
|---|---|---|
| Consumption YTD | Year-to-date consumption | kWh / m³ |
| Annual Cap | Estimated annual consumption cap (electricity only) | kWh |
| Annual Cap Usage | Percentage of the annual cap used so far (electricity only); `delta_percentage` from NeN's own pacing indicator is exposed as an attribute | % |
| Last Day Consumption | Latest smart meter daily reading (electricity only) | kWh |
| Last Month Consumption | Latest distributor monthly reading (gas only) | m³ |
| Monthly Rate | Current monthly subscription fee, net of any discount; the pre-discount rate, the discount, a per-category cost breakdown, the offer type and the contract activation/end/recalculation dates are exposed as attributes | EUR |
| Unit Price | Current commodity unit price | EUR/kWh or EUR/m³ |
| Last Bill Date | Emission date of the most recent bill | date |
| Last Bill Charge Date | Direct-debit charge date of the most recent bill | date |
| Last Bill Status | Payment status of the most recent bill (e.g. `PAY_OK`); amount/number/residual exposed as attributes | - |

## Requirements

- Home Assistant 2026.4.4 or later
- Active NeN account at [nen.it](https://www.nen.it)

## Installation

### HACS (Recommended)

Requires HACS to be installed already.

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=abonforti&repository=nen-hacs-component&category=integration)

Then click **Download**, and restart Home Assistant.

Or add it by hand, if the button above does not reach your instance:

1. Open the **HACS** panel in Home Assistant
2. Click the **⋮** menu (top right) → **Custom repositories**
3. Add repository URL: `https://github.com/abonforti/nen-hacs-component`
4. Select type **Integration** and click **Add**
5. Search HACS for "NeN Energy", open it and click **Download**
6. Restart Home Assistant

### Manual

1. Download this repository
2. Copy `custom_components/nen/` to your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant

## Configuration

Once the integration is downloaded and Home Assistant has restarted:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nen)

Or start it by hand:

1. Navigate to Settings → Devices & Services → Integrations
2. Click **+ Add Integration** and search for "NeN Energy"

Then:

1. Enter your NeN account email and password
2. A separate device and sensor set will be created for each contract/POD in your account

To set up only some of them, open the integration's **Configure** menu and clear the contracts you do not want. Their devices and entities are removed. Contracts added to your NeN account later appear automatically.

## Energy Dashboard Integration

These sensors expose account-level data (consumption totals, billing info). The sensors are **not suitable as primary sources** for the Home Assistant Energy Dashboard.

For grid consumption:
- **Electricity**: use a real-time clamp meter (e.g., Shelly EM) paired with the NeN Energy sensors as sanity checks
- **Gas**: pick the **NeN Gas** statistic as the gas source. NeN reports gas by the month and about two months late, so the integration writes the whole history to long-term statistics, with each month in its own place. There is no daily detail: a month appears as a single value on its first day.

YTD sensors are useful for detecting anomalies or validating billing accuracy.

## Roadmap / TODO

- [ ] **Il Robo integration**: NeN's AI-based consumption optimization feature (`isRoboActive` field). The author does not have this feature enabled. Pull requests welcome from users who do.
- [ ] Contract renewal date sensor

## Disclaimer

*This integration is not affiliated with or endorsed by NeN S.r.l. It uses NeN's unofficial API, which may change without notice. Use at your own risk.*

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
